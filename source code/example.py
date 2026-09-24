from dataclasses import dataclass, field
from enum import Enum
import os
from typing import List, Tuple

import json

import yaml

@dataclass
class Example:
    input: str = "example input contract"
    output: str = "example output"


def load_examples_from_files(folder=None, filename=None) -> List[Example]:
    exadict_list = []
    file_list = []
    if filename:
        file_list = [filename]
    else:
        for root, ds, fs in os.walk(folder):
            for f in fs:
                fullname = os.path.join(root, f)
                file_list.append(fullname)
    for fn in file_list:
        data = yaml.safe_load(open(fn, "r"))
        #print(data)
        for ins in data["examples"]:
            exadict = {'input':'','output':''}
            exadict['input'] = data["examples"][ins]["input"]
            exadict['output'] = data["examples"][ins]["output"]
            exadict_list.append(exadict)
    #print(exadict_list)
    return exadict_list
