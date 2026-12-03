import json
from pathlib import Path
import numpy as np
from scipy.optimize import linear_sum_assignment
import pandas as pd

def add_source(set:set, sourcepath:str):
    return {f"{sourcepath}/" + s for s in set}


def refine_shapes(shape_list:list):

    refined_shapes = []

    for shape in shape_list:
        shape_no_predicate = shape.split(":")[-1]

        if shape_no_predicate == "isContinuousPropertyShape":
            shape_no_predicate = "isNumericDatatypePropertyShape"

        if shape_no_predicate == "isTabularDatasetShape":
                    shape_no_predicate = "isArrayShape"

        refined_shapes.append(shape_no_predicate)

    return refined_shapes

    


def check_shapes(base_shapes:list, predicted_shapes:list, path=""):
    base_set = set(refine_shapes(base_shapes))
    predicted_set = set(refine_shapes(predicted_shapes))

    TP = add_source(base_set & predicted_set,path)
    FN = add_source(base_set - predicted_set,path)
    FP = add_source(predicted_set - base_set,path)

    return TP, FN, FP

def check_io_instance(base_io:dict, predicted_io:dict, path=""):
    TP_feature, FN_feature, FP_feature = check_shapes(base_io.get("feature_properties",[]), predicted_io.get("feature_properties", []), path+"/feature_properties")
    TP_label, FN_label, FP_label = check_shapes(base_io.get("label_properties",[]), predicted_io.get("label_properties",[]), path+"/label_properties")
    TP_dataset, FN_dataset, FP_dataset = check_shapes(base_io.get("dataset_properties",[]), predicted_io.get("dataset_properties",[]), path+"/dataset_properties")

    return TP_feature | TP_label | TP_dataset, FN_feature | FN_label | FN_dataset, FP_feature | FP_label | FP_dataset

def get_best_pairs(group_a, group_b, affinity):
    scores = np.array([
        [affinity(a, b) for b in group_b]
        for a in group_a])

    rows, cols = linear_sum_assignment(scores, maximize=True)
    pairs = [
        (group_a[i], group_b[j], scores[i, j], i, j)
        for i, j in zip(rows, cols)
    ]

    matched_a = set(rows)
    matched_b = set(cols)

    unmatched_a = [(a, i) for i, a in enumerate(group_a) if i not in matched_a]
    unmatched_b = [(b, j) for j, b in enumerate(group_b) if j not in matched_b]

    return pairs, unmatched_a, unmatched_b

def compute_affinity(base_io_instance:dict, predicted_io_instance:dict):
    TP, FN, FP = check_io_instance(base_io_instance, predicted_io_instance)
    return len(TP)/(len(TP)+len(FN))


def check_io(base_io:list, predicted_io:list, path=""):
    if len(base_io) == 0 and  len(predicted_io) == 0:
        return (set() for _ in range(3))
    elif (len(base_io) == 1 and len(predicted_io) == 1):
        return check_io_instance(base_io[0], predicted_io[0], path=path+"/0")
    else:
        pairs, unmatched_a, unmatched_b = get_best_pairs(base_io, predicted_io, compute_affinity)
        TP, FN, FP = (set() for _ in range(3))

        for (base_instance,predicted_instance,affinity, base_index, predicted_index) in pairs:
            TP_pair, FN_pair, FP_pair = check_io_instance(base_instance, predicted_instance, path+f"/{base_index}-{predicted_index}")
            TP |= TP_pair
            FN |= FN_pair
            FP |= FP_pair

        for (base_instance, base_index) in unmatched_a:
            TP_a, FN_a, FP_a = check_io_instance(base_instance, dict(), path+f"/{base_index}-None")
            FN |= FN_a
            assert TP_a == set() and FP_a == set()

        for (predicted_instance, predicted_index) in unmatched_b:
            TP_b, FN_b, FP_b = check_io_instance(dict(), predicted_instance, path+f"/None-{predicted_index}")
            FP |= FP_b
            assert TP_b == set() and FN_b == set()

        return TP, FN, FP


def check_model(base_model:dict, predicted_model:dict, path=""):

    base_type = base_model.get("model_type")
    predicted_type = predicted_model.get("model_type")

    TP, FN, FP = (set() for _ in range(3))
    if base_type == predicted_type:
        TP = {path+"/model"}
    elif base_type is None and predicted_type is not None:
        FP = {path+"/model"}
    elif base_type is not None and predicted_type is None:
        FN = {path+"/model"}
    return TP, FN, FP

def compute_component_affinity(base_component:dict, predicted_component:dict):
    TP, FN, FP = compute_metrics(base_component, predicted_component)
    return len(TP)/(len(TP)+len(FN))

def compute_metrics(base:dict, predicted:dict, path=""):

    classes_dict = {
        'inputs' : (check_io, []),
        'data_outputs' : (check_io, []),
        'model_input': (check_model, {}),
        'model_output': (check_model, {})
    }
    TP, FN, FP = (set() for _ in range(3))
    for key, (function, default_value) in classes_dict.items():
        tp, fn, fp = function(base.get(key, default_value), predicted.get(key, default_value),path=path+f"/{key}")
        TP |= tp
        FN |= fn
        FP |= fp
    return TP, FN, FP

def compute_metrics_component(base_component_json:dict, predicted_component_json:dict):

    base_elements = list(base_component_json.keys())
    predicted_elements = list(predicted_component_json.keys())

    if len(base_elements) == 1 and len(predicted_elements) == 1:
        TP, FN, FP = compute_metrics(base_component_json[base_elements[0]], 
                                     predicted_component_json[predicted_elements[0]],
                                     f"{base_elements[0]}")
        
    else:
        pairs, unmatched_base, unmatched_predicted = get_best_pairs(list(base_component_json.values()), 
                                                                    list(predicted_component_json.values()), 
                                                                    compute_component_affinity)
        TP, FN, FP = (set() for _ in range(3))

        for (base_instance,predicted_instance,affinity, base_index, predicted_index) in pairs:
            TP_pair, FN_pair, FP_pair = compute_metrics(base_instance, predicted_instance, 
                                                        f"/{base_elements[base_index]}-{predicted_elements[predicted_index]}")
            TP |= TP_pair
            FN |= FN_pair
            FP |= FP_pair

        for (base_instance, base_index) in unmatched_base:
            TP_a, FN_a, FP_a = check_io_instance(base_instance, dict(), f"/{base_elements[base_index]}-None")
            FN |= FN_a
            assert TP_a == set() and FP_a == set()

        for (predicted_instance, predicted_index) in unmatched_predicted:
            TP_b, FN_b, FP_b = check_io_instance(dict(), predicted_instance, f"/None-{predicted_elements[base_index]}")
            FP |= FP_b
            assert TP_b == set() and FN_b == set()

    return TP, FN, FP


def main(usedag=False):
    llmpath = Path("./evaluation/auto_population/data/llm")
    dagpath = Path("./evaluation/auto_population/data/llm+dag")
    manualpath = Path("./evaluation/auto_population/data/manual")

    with open('./evaluation/auto_population/sklearn_miner_sampled.json') as f:
        impls = json.load(f)

    impls_names = sorted(impls.keys())
    metrics_df = pd.DataFrame(columns=["component", "TP", "FN", "FP", "Precision", "Recall", "TP_shapes", "FN_shapes", "FP_shapes"])

    for key in impls_names:

        print("Checking", key)
        with open(manualpath/f"{key}.json") as f:
            manual = json.load(f)

        if usedag:
            with open(dagpath/f"{key}.json") as f:
                        llm = json.load(f)
        else:
            with open(llmpath/f"{key}.json") as f:
                llm = json.load(f)

        TP, FN, FP = compute_metrics_component(manual, llm)
        metrics_df.loc[len(metrics_df)] = [key, len(TP), len(FN), len(FP), len(TP)/(len(TP)+len(FN)), len(TP)/(len(TP)+len(FP)), TP, FN, FP] 

    prec = metrics_df['TP'].sum()/(metrics_df['TP'].sum()+metrics_df['FN'].sum())
    rec = metrics_df['TP'].sum()/(metrics_df['TP'].sum()+metrics_df['FP'].sum())

    print("Precision", prec)
    print("Recall", rec)

    if usedag:
        metrics_df.to_csv("./metrics_dagd.csv", index=False, header=True)
    else:
        metrics_df.to_csv("./metrics_llm_.csv", index=False, header=True)


main(usedag=True)






    
