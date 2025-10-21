"""Utility modules for workspace management."""

from .settings import set_autoreload, get_main_env_settings, hide_warnings

__all__ = [
    'set_autoreload',
    'get_main_env_settings',
    'hide_warnings',
]

# Optional imports - only available if dependencies installed
try:
    from .devices import (
        count_cuda_devices,
        count_mps_devices,
        get_device_info,
        cuda_device_report,
        set_cuda_visibles,
    )
    __all__.extend([
        'count_cuda_devices',
        'count_mps_devices',
        'get_device_info',
        'cuda_device_report',
        'set_cuda_visibles',
    ])
except ImportError:
    pass

try:
    from .archive import create_archive, count_files
    __all__.extend(['create_archive', 'count_files'])
except ImportError:
    pass

from .structure import print_directory_structure
__all__.append('print_directory_structure')

