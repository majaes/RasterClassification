# SemiAutomaticClassificationPlugin
# The Semi-Automatic Classification Plugin for QGIS allows for the supervised 
# classification of remote sensing images, providing tools for the download, 
# the preprocessing and postprocessing of images.
# begin: 2012-12-29
# Copyright (C) 2012-2026 by Luca Congedo.
# Author: Luca Congedo
# Email: ing.congedoluca@gmail.com
#
# This file is part of SemiAutomaticClassificationPlugin.
# SemiAutomaticClassificationPlugin is free software: you can redistribute it 
# and/or modify it under the terms of the GNU General Public License 
# as published by the Free Software Foundation, 
# either version 3 of the License, or (at your option) any later version.
# SemiAutomaticClassificationPlugin is distributed in the hope that it will be 
# useful, but WITHOUT ANY WARRANTY; without even the implied warranty
# of MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.
# See the GNU General Public License for more details.
# You should have received a copy of the GNU General Public License
# along with SemiAutomaticClassificationPlugin. 
# If not, see <https://www.gnu.org/licenses/>.


import ctypes
import sys
import datetime
import os
import random

cfg = __import__(str(__name__).split('.')[0] + '.core.config', fromlist=[''])


# get time
def get_time():
    return datetime.datetime.now().strftime('%Y%m%d_%H%M%S%f')


# get date
def get_date():
    return datetime.datetime.now().strftime('%Y_%m_%d')


# physical memory of the computer in MB (None when it cannot be read)
def total_memory_mb():
    try:
        if sys.platform.startswith('win'):
            class MemoryStatusEx(ctypes.Structure):
                _fields_ = [
                    ('length', ctypes.c_ulong), ('memoryLoad', ctypes.c_ulong),
                    ('totalPhys', ctypes.c_ulonglong),
                    ('availPhys', ctypes.c_ulonglong),
                    ('totalPageFile', ctypes.c_ulonglong),
                    ('availPageFile', ctypes.c_ulonglong),
                    ('totalVirtual', ctypes.c_ulonglong),
                    ('availVirtual', ctypes.c_ulonglong),
                    ('availExtendedVirtual', ctypes.c_ulonglong)
                ]

            memory_status = MemoryStatusEx()
            memory_status.length = ctypes.sizeof(MemoryStatusEx)
            # noinspection PyUnresolvedReferences
            if ctypes.windll.kernel32.GlobalMemoryStatusEx(
                    ctypes.byref(memory_status)):
                return int(memory_status.totalPhys / 1048576)
        elif sys.platform.startswith('darwin'):
            return None
        else:
            with open('/proc/meminfo') as info:
                for line in info:
                    if line.startswith('MemTotal'):
                        return int(int(line.split()[1]) / 1024)
    except Exception as err:
        cfg.log_exception(err)
    return None


# default RAM value (MB) of the processing: a quarter of the physical memory
def default_ram():
    total = total_memory_mb()
    return max(1000, int(total / 4)) if total is not None else 2048


# RAM value (MB) for the processing: at most a quarter of the physical memory
# (each process of the processing uses it; a larger value makes the computer
# swap and a run of hours instead of minutes). The library reads a value
# below 1000 as gigabytes, so such a value (a wrong one) is replaced by the
# default.
def limit_ram(value):
    if int(value) < 1000:
        return default_ram()
    return min(int(value), default_ram())


# find available RAM
# noinspection SpellCheckingInspection
def find_available_ram():
    try:
        cfg.qgis_registry[cfg.reg_ram_value] = default_ram()
        cfg.dialog.ui.RAM_spinBox.setValue(
            cfg.qgis_registry[cfg.reg_ram_value]
        )
    except Exception as err:
        cfg.log_exception(err)



# find available processors
def find_available_processors():
    try:
        threads = os.cpu_count()
        cfg.dialog.ui.CPU_spinBox.setValue(int((threads + 1) / 2))
    except Exception as err:
        cfg.log_exception(err)
        cfg.dialog.ui.CPU_spinBox.setValue(2)


# get random integer
def random_integer(minimum, maximum):
    return random.randint(minimum, maximum)


# get random color
def random_color():
    r = random.randint(0, 255)
    g = random.randint(0, 255)
    b = random.randint(0, 255)
    return '#%02x%02x%02x' % (r, g, b)
