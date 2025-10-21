"""Command-line interface for workspacer.

Provides CLI commands for initializing workspaces, validating configurations,
and managing paths.
"""

import sys
import argparse
from pathlib import Path
from typing import Optional

from . import __version__
from .core.config import load_config, get_config, save_config
from .core.paths import add_path, get_workspace_root, PathManager
from .core.validation import validate_required_paths, ValidationError


def cmd_init(args) -> int:
    """Initialize a new workspace configuration."""
    from . import init_workspace
    
    paths = {}
    if args.paths:
        # Parse path definitions from command line
        for path_def in args.paths:
            if '=' in path_def:
                key, value = path_def.split('=', 1)
                paths[key.strip()] = value.strip()
    
    try:
        config_file = init_workspace(
            directory=args.directory,
            workspace_root=args.root,
            paths=paths if paths else None,
            config_format=args.format
        )
        print(f"Initialized workspace config: {config_file}")
        print(f"Edit {config_file} to customize your workspace paths")
        return 0
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


def cmd_config(args) -> int:
    """Display current workspace configuration."""
    try:
        config = get_config()
        
        print("Workspace Configuration:")
        print(f"  Root: {config.get('workspace_root', 'Not set')}")
        print()
        
        paths = config.get('paths', {})
        if paths:
            print("Configured Paths:")
            for name, path in paths.items():
                print(f"  {name}: {path}")
        else:
            print("No paths configured")
        
        print()
        
        required = config.get('required_paths', [])
        if required:
            print(f"Required Paths: {', '.join(required)}")
        
        return 0
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


def cmd_validate(args) -> int:
    """Validate workspace configuration."""
    try:
        config = get_config()
        validated = validate_required_paths(config, create_missing=args.create)
        
        if validated:
            print(f"✓ Validated {len(validated)} required path(s):")
            for path_name in validated:
                print(f"  ✓ {path_name}")
        else:
            print("No required paths to validate")
        
        return 0
    except ValidationError as e:
        print(f"Validation failed:", file=sys.stderr)
        print(str(e), file=sys.stderr)
        return 1
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


def cmd_add(args) -> int:
    """Add a path to sys.path."""
    try:
        if args.from_config:
            # Add path from configuration
            path_manager = PathManager()
            path_manager.add(args.path)
            resolved_path = getattr(path_manager, args.path)
            print(f"Added to sys.path: {resolved_path}")
        else:
            # Add path directly
            add_path(args.path)
            print(f"Added to sys.path: {args.path}")
        
        return 0
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


def cmd_paths(args) -> int:
    """List configured paths."""
    try:
        path_manager = PathManager()
        paths = path_manager.list()
        
        if not paths:
            print("No paths configured")
            return 0
        
        print("Configured Paths:")
        for path_name in paths:
            resolved = getattr(path_manager, path_name)
            exists = Path(resolved).exists()
            status = "✓" if exists else "✗"
            print(f"  {status} {path_name}: {resolved}")
        
        return 0
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


def cmd_info(args) -> int:
    """Display workspace information."""
    try:
        config = get_config()
        root = get_workspace_root(config)
        
        print(f"Workspacer v{__version__}")
        print()
        print(f"Workspace Root: {root}")
        print(f"Root exists: {'Yes' if Path(root).exists() else 'No'}")
        print()
        
        paths = config.get('paths', {})
        print(f"Configured paths: {len(paths)}")
        
        required = config.get('required_paths', [])
        if required:
            print(f"Required paths: {len(required)}")
        
        return 0
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


def main(argv: Optional[list] = None) -> int:
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        prog='workspacer',
        description='Workspace management for data science projects'
    )
    parser.add_argument(
        '--version',
        action='version',
        version=f'%(prog)s {__version__}'
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # init command
    init_parser = subparsers.add_parser(
        'init',
        help='Initialize a new workspace configuration'
    )
    init_parser.add_argument(
        '-d', '--directory',
        default='.',
        help='Directory to create config in (default: current directory)'
    )
    init_parser.add_argument(
        '-r', '--root',
        help='Workspace root path (default: directory)'
    )
    init_parser.add_argument(
        '-p', '--paths',
        nargs='*',
        help='Path definitions (e.g., data=./data models=./models)'
    )
    init_parser.add_argument(
        '-f', '--format',
        choices=['yaml', 'json', 'env'],
        default='yaml',
        help='Config file format (default: yaml)'
    )
    
    # config command
    config_parser = subparsers.add_parser(
        'config',
        help='Display current workspace configuration'
    )
    
    # validate command
    validate_parser = subparsers.add_parser(
        'validate',
        help='Validate workspace configuration'
    )
    validate_parser.add_argument(
        '-c', '--create',
        action='store_true',
        help='Create missing required directories'
    )
    
    # add command
    add_parser = subparsers.add_parser(
        'add',
        help='Add a path to sys.path'
    )
    add_parser.add_argument(
        'path',
        help='Path name (from config) or directory path'
    )
    add_parser.add_argument(
        '-c', '--from-config',
        action='store_true',
        help='Load path from configuration'
    )
    
    # paths command
    paths_parser = subparsers.add_parser(
        'paths',
        help='List configured paths'
    )
    
    # info command
    info_parser = subparsers.add_parser(
        'info',
        help='Display workspace information'
    )
    
    args = parser.parse_args(argv)
    
    if not args.command:
        parser.print_help()
        return 0
    
    # Route to command handler
    commands = {
        'init': cmd_init,
        'config': cmd_config,
        'validate': cmd_validate,
        'add': cmd_add,
        'paths': cmd_paths,
        'info': cmd_info,
    }
    
    return commands[args.command](args)


if __name__ == '__main__':
    sys.exit(main())

