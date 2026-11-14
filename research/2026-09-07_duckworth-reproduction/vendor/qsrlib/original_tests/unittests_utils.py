
import sys as _layout_sys
from pathlib import Path as _LayoutPath
_layout_root = next(p for p in _LayoutPath(__file__).resolve().parents if (p / "project_layout.py").is_file())
if str(_layout_root) not in _layout_sys.path: _layout_sys.path.insert(0, str(_layout_root))
from project_layout import historical_json as _layout_json
#!/usr/bin/env python
# -*- coding: utf-8 -*-

import json
import csv
from roslib.packages import find_resource
from qsrlib_io.world_trace import Object_State, World_Trace

PKG = 'qsr_lib'

def unittest_get_qsrs_as_one_long_list(world_qsrs):
    ret = []
    for t in world_qsrs.get_sorted_timestamps():
        for oname in sorted(world_qsrs.trace[t].qsrs.keys()):
            ret.append(",".join([str(t), oname, str(world_qsrs.trace[t].qsrs[oname].qsr)]))
    return ret

def unittest_get_multiple_qsrs_as_one_long_list(world_qsrs, which_qsrs):
    ret = []
    for t in world_qsrs.get_sorted_timestamps():
        for oname in sorted(world_qsrs.trace[t].qsrs.keys()):
            qsrs_str_list = []
            for which_qsr in which_qsrs:
                try:
                    qsrs_str_list.append(which_qsr + ":" + str(world_qsrs.trace[t].qsrs[oname].qsr[which_qsr]))
                except KeyError:
                    pass
            ret.append(",".join([str(t), oname, str(qsrs_str_list)]))
    return ret


def unittest_write_qsrs_as_one_long_list(qsrs_list, filename):
    with open(filename, "w") as f:
        json.dump(qsrs_list, f)

def unittest_read_qsrs_as_one_long_list(filename):
    with open(filename, "r") as f:
        return _layout_json.load(f)

