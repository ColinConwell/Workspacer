"""Device utilities for GPU/MPS management (optional torch/pandas dependencies).

Provides utilities for detecting and managing CUDA GPUs, Apple Silicon MPS devices,
and reporting device memory/status.
"""

import os
import subprocess
import xml.etree.ElementTree as ET
from typing import Optional, List, Dict, Any, Union

# Optional imports
try:
    import pandas as pd
    HAS_PANDAS = True
except ImportError:
    HAS_PANDAS = False

try:
    import torch
    HAS_TORCH = True
except ImportError:
    HAS_TORCH = False


def count_cuda_devices() -> int:
    """Count available CUDA devices using nvidia-smi.
    
    Returns:
        Number of CUDA devices, or 0 if nvidia-smi not available
        
    Example:
        >>> count = count_cuda_devices()
        >>> print(f"Found {count} CUDA devices")
    """
    command = ["nvidia-smi", "--query-gpu=gpu_name", 
               "--format=csv,noheader,nounits"]
    
    try:
        output = subprocess.check_output(command, stderr=subprocess.DEVNULL)
        return len(output.decode("utf-8").strip().split("\n"))
    except (subprocess.CalledProcessError, FileNotFoundError):
        return 0


def count_mps_devices() -> int:
    """Count available MPS (Metal Performance Shaders) devices on Apple Silicon.
    
    Returns:
        1 if MPS is available, 0 otherwise
        
    Example:
        >>> count = count_mps_devices()
        >>> if count > 0:
        ...     print("MPS available!")
    """
    if not HAS_TORCH:
        return 0
    
    try:
        if hasattr(torch.backends, 'mps') and torch.backends.mps.is_available():
            return 1
    except Exception:
        pass
    
    return 0


def get_device_info() -> Dict[str, Any]:
    """Get information about available compute devices.
    
    Detects CUDA, MPS, and CPU availability.
    
    Returns:
        Dictionary with device information
        
    Example:
        >>> info = get_device_info()
        >>> print(info)
        {'cuda': {'available': True, 'count': 2},
         'mps': {'available': False, 'count': 0},
         'default': 'cuda'}
    """
    info = {
        'cuda': {
            'available': False,
            'count': 0
        },
        'mps': {
            'available': False,
            'count': 0
        },
        'cpu': {
            'available': True
        }
    }
    
    # Check CUDA
    cuda_count = count_cuda_devices()
    if cuda_count > 0:
        info['cuda']['available'] = True
        info['cuda']['count'] = cuda_count
    
    # Check MPS
    mps_count = count_mps_devices()
    if mps_count > 0:
        info['mps']['available'] = True
        info['mps']['count'] = mps_count
    
    # Determine default device
    if info['cuda']['available']:
        info['default'] = 'cuda'
    elif info['mps']['available']:
        info['default'] = 'mps'
    else:
        info['default'] = 'cpu'
    
    return info


def get_nvidia_smi(device_ids: Optional[Union[int, List[int]]] = None,
                  accessible: bool = False,
                  to_pandas: bool = False,
                  **kwargs) -> Union[Dict, Any]:
    """Get NVIDIA GPU information using nvidia-smi.
    
    Args:
        device_ids: Specific device ID(s) to query
        accessible: If True, use simplified key names
        to_pandas: If True, return pandas DataFrame (requires pandas)
        **kwargs: Additional options (check_visible, device_prefix)
        
    Returns:
        Dictionary of GPU information, or pandas DataFrame if to_pandas=True
        
    Example:
        >>> info = get_nvidia_smi()
        >>> print(info[0]['GPU Name'])
        NVIDIA RTX 3090
    """
    accessible_names = {
        'GPU ID': 'gpu_id',
        'GPU Name': 'name',
        'Device Name': 'device_name',
        'Utilization (%)': 'utilization',
        '# Processes': 'n_processes',
        'Total Memory': 'total_memory',
        'Used Memory': 'used_memory',
        'Free Memory': 'free_memory',
        'Used Memory (%)': 'used_memory_%',
        'Free Memory (%)': 'free_memory_%'
    }
    
    try:
        command = "nvidia-smi -q -x"
        gpu_info_xml = subprocess.check_output(command, shell=True, stderr=subprocess.DEVNULL)
        gpu_info_tree = ET.fromstring(gpu_info_xml)
    except (subprocess.CalledProcessError, FileNotFoundError):
        return {} if not to_pandas else (pd.DataFrame() if HAS_PANDAS else {})
    
    check_visible_devices = kwargs.pop('check_visible', False)
    visible_devices = range(len(gpu_info_tree.findall("gpu")))
    visible_devices_setting = os.environ.get('CUDA_VISIBLE_DEVICES', None)
    if visible_devices_setting is not None and check_visible_devices:
        visible_devices = list(map(int, visible_devices_setting.split(',')))
    
    device_prefix = kwargs.pop('device_prefix', 'cuda:')
    
    if device_ids is not None:
        if not isinstance(device_ids, list):
            device_ids = [device_ids]
    
    gpu_info, device_id = {}, -1
    for gpu_i, gpu in enumerate(gpu_info_tree.findall("gpu")):
        if gpu_i in visible_devices:
            device_id += 1
            
            if device_ids is not None and gpu_i not in device_ids:
                continue
            
            device_name = f"{device_prefix}{device_id}"
            memory_info = gpu.find("fb_memory_usage")
            product_name = gpu.find("product_name").text
            
            gpu_id = gpu.attrib['id']
            
            used_memory = round(int(memory_info.find("used").text.split()[0]) / 1024, 2)
            free_memory = round(int(memory_info.find("free").text.split()[0]) / 1024, 2)
            total_memory = round(int(memory_info.find("total").text.split()[0]) / 1024, 2)
            used_memory_percent = round(used_memory / total_memory * 100, 2)
            free_memory_percent = round(free_memory / total_memory * 100, 2)
            
            processes = gpu.find("processes")
            num_processes = 0
            if processes is not None:
                num_processes = len(processes.findall("process_info"))
            
            gpu_info[device_id] = {
                "GPU ID": gpu_id,
                "GPU Name": product_name,
                "Device Name": device_name,
                "Free Memory": f"{free_memory} GB",
                "Used Memory": f"{used_memory} GB",
                "Total Memory": f"{total_memory} GB",
                "Free Memory (%)": free_memory_percent,
                "Used Memory (%)": used_memory_percent,
                "# Processes": num_processes,
            }
    
    iterator = range(len(gpu_info)) if device_ids is None else device_ids
    
    if accessible:
        gpu_info = [{accessible_names[key]: value for key, value in
                     gpu_info[i].items()} for i in iterator]
    
    if to_pandas:
        if not HAS_PANDAS:
            raise ImportError("pandas is required for to_pandas=True. Install with: pip install pandas")
        
        if not isinstance(gpu_info, list):
            gpu_info = list(gpu_info.values())
        if len(gpu_info) == 1:
            return pd.Series(gpu_info[0])
        else:
            return pd.DataFrame(gpu_info)
    
    return {i: gpu_info[i] for i in iterator}


def cuda_device_report(device_ids: Optional[Union[int, List[int]]] = None,
                      simple: bool = True,
                      pretty: bool = True,
                      to_pandas: bool = False,
                      to_dict: bool = False,
                      **kwargs) -> Optional[Union[Dict, Any]]:
    """Print or return CUDA device report.
    
    Args:
        device_ids: Specific device ID(s) to report
        simple: If True, use simple one-line format
        pretty: If True, use pretty-printed format
        to_pandas: If True, return pandas DataFrame
        to_dict: If True, return dictionary
        **kwargs: Additional options
        
    Returns:
        None (prints), or DataFrame/dict if requested
        
    Example:
        >>> cuda_device_report()  # Prints report
        (0) NVIDIA RTX 3090: 24.0 GB (95.2% Free)
        
        >>> df = cuda_device_report(to_pandas=True)  # Returns DataFrame
    """
    if device_ids is not None:
        if not isinstance(device_ids, list):
            device_ids = [device_ids]
        if not all(isinstance(id, int) for id in list(device_ids)):
            raise ValueError('device_ids must be integer IDs or list thereof')
    
    nvidia_smi_info = get_nvidia_smi(device_ids, not pretty, to_pandas, **kwargs)
    
    if to_pandas and to_dict:
        raise ValueError('to_pandas and to_dict cannot both be True')
    
    if to_pandas or to_dict:
        return nvidia_smi_info
    
    def make_accessible(key):
        return key.lower().replace(' ', '_').replace('(', '').replace(')', '')
    
    report_keys = ['GPU Name', 'Total Memory', 'Used Memory',
                   'Free Memory', 'Free Memory (%)']
    
    accessible_info = {i: {make_accessible(key): val for key, val
                          in info.items()} for i, info in nvidia_smi_info.items()}
    
    if not pretty:
        report_keys = [make_accessible(key) for key in report_keys]
    
    report_keys = kwargs.pop('report_keys', report_keys)
    
    if device_ids is None:
        device_ids = list(nvidia_smi_info.keys())
    
    for index, id in enumerate(device_ids):
        report = accessible_info[id]
        if simple:
            print(f"({id}) {report['gpu_name']}: {report['total_memory']}"
                  + f" ({report['free_memory_%']}% Free)")
        else:
            if index > 0:
                print('')
            
            printout = '\n  '.join([f'{key}: {value}' for key, value
                                   in nvidia_smi_info[id].items()
                                   if key in report_keys])
            
            print(f'({id})', printout)


def torch_device_report(device: Union[int, str],
                       readable: bool = True,
                       pretty: bool = True,
                       to_pandas: bool = True,
                       **extra_kwargs) -> Optional[Union[Dict, Any]]:
    """Get PyTorch device report (requires torch).
    
    Args:
        device: Device index or string (e.g., 0 or 'cuda:0')
        readable: If True, format values as human-readable strings
        pretty: If True, use pretty key names
        to_pandas: If True, return pandas Series
        **extra_kwargs: Additional options
        
    Returns:
        pandas Series or None (prints)
        
    Example:
        >>> report = torch_device_report(0)  # Returns Series
        >>> print(report['GPU Name'])
        NVIDIA RTX 3090
    """
    if not HAS_TORCH:
        raise ImportError("torch is required. Install with: pip install torch")
    
    from torch.cuda import get_device_properties
    from torch.cuda.memory import mem_get_info
    
    device_props = get_device_properties(device)
    device_memory = mem_get_info(device)
    
    free_memory = device_memory[1] - device_memory[0]
    
    report_info = {
        'gpu_name': device_props.name,
        'total_memory': device_memory[1],
        'used_memory': device_memory[0],
        'free_memory': free_memory,
        'free_memory_(%)': (device_memory[0] / device_memory[1]) * 100
    }
    
    def key_to_title(key):
        return key.replace('_', ' ').title().replace('Gpu', 'GPU')
    
    def make_readable(val):
        if isinstance(val, (float, int)):
            if val <= 100.0:
                return f'{val:.1f}%'
            else:
                return f'{val / 1024**3:.2f}GB'
        return val
    
    if readable:
        report_info = {k: make_readable(v) for k, v in report_info.items()}
    
    if pretty:
        report_info = {key_to_title(k): v for k, v in report_info.items()}
    
    if to_pandas:
        if not HAS_PANDAS:
            raise ImportError("pandas is required for to_pandas=True. Install with: pip install pandas")
        return pd.Series(report_info)
    
    print('\n  '.join([f'{key}: {value}' for key, value in report_info.items()]))


def set_cuda_visibles(*args, report: Optional[str] = 'torch', **kwargs) -> Optional[Any]:
    """Set CUDA_VISIBLE_DEVICES environment variable.
    
    Args:
        *args: Device IDs to make visible
        report: Report type ('torch', 'nvidia', or None)
        **kwargs: Additional options (verbose, to_pandas)
        
    Returns:
        None or DataFrame if to_pandas=True
        
    Example:
        >>> set_cuda_visibles(0, 1)  # Make devices 0 and 1 visible
        (0) NVIDIA RTX 3090: 24.0 GB (95.2% Free)
        (1) NVIDIA RTX 3090: 24.0 GB (94.8% Free)
        
        >>> set_cuda_visibles()  # CPU only
    """
    devices = []
    for arg in args:
        devices += [arg] if not isinstance(arg, (list, tuple)) else list(arg)
    
    if kwargs.pop('verbose', False):
        print('Visible Devices:', devices)
    
    if len(devices) >= 1:
        os.environ['CUDA_VISIBLE_DEVICES'] = ','.join(map(str, devices))
    else:
        os.environ['CUDA_VISIBLE_DEVICES'] = ''
        if report is not None:
            print('Running all operations on CPU')
        return
    
    if report == 'nvidia':
        cuda_device_report(devices)
    elif report == 'torch':
        if not HAS_TORCH:
            print(f"Torch not available. Set devices: {devices}")
            return
        
        device_reports = []
        for index, device in enumerate(devices):
            device_reports.append(torch_device_report(index))
        
        if kwargs.pop('to_pandas', False):
            if not HAS_PANDAS:
                raise ImportError("pandas is required. Install with: pip install pandas")
            return pd.DataFrame(device_reports)
        
        for id, report in enumerate(device_reports):
            print(f"({id}) {report['GPU Name']}: {report['Total Memory']}"
                  + f" ({report['Free Memory (%)']} Free)")


# Aliases for convenience
cuda_visibles = set_cuda_visibles

