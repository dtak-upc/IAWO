import random
import math
import json

import ontology_population.operationalization.sklearn_miner as sklearn_miner


estimators = [sklearn_miner.estimators_transf, sklearn_miner.estimators_classification, sklearn_miner.estimators_reg, sklearn_miner.estimators_clus]
percentage = 20

sampled_estimators = {}

random.seed(33445566)
for estimator in estimators:
    n = math.ceil(len(estimator.keys()) * percentage / 100)
    random_sample = dict(random.sample(list(estimator.items()), n))
    sampled_estimators |= random_sample

print(sampled_estimators.keys())

with open('./evaluation/auto_population/sklearn_miner_sampled.json',mode='w') as f:
    json.dump(sampled_estimators,f)