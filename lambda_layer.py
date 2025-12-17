#!/usr/bin/env python3

import os
import subprocess
import platform
import sys
from pathlib import Path

def run_platform_script(layer_path, script_template):
    """Run platform-specific script for a layer"""
        
    # Check if python.zip already exists in the layer path
    python_zip_path = os.path.join(layer_path, 'python.zip')
    if os.path.exists(python_zip_path):
        print("DEBUG: python.zip for lambda layer already exists, skipping script execution")
        return True
    
    if not os.path.exists(script_template):
        print(f"Script template not found: {script_template}")
        return False
    
    # Create temporary script with path substitution
    temp_script = os.path.join(layer_path, "temp_script")
    
    with open(script_template, 'r') as template:
        content = template.read().replace('$path', f'./{layer_path}')
    
    if platform.system() == 'Windows':
        temp_script += '.ps1'
        with open(temp_script, 'w') as f:
            f.write(content)
        
        try:
            result = subprocess.run(['powershell', '-ExecutionPolicy', 'Bypass', '-File', temp_script], 
                                  capture_output=True, text=True, check=True)
            return True
        except subprocess.CalledProcessError as e:
            print(f"Script execution failed: {e}")
            return False
        finally:
            if os.path.exists(temp_script):
                os.remove(temp_script)
    else:
        temp_script += '.sh'
        with open(temp_script, 'w') as f:
            f.write(content)
        os.chmod(temp_script, 0o755)
        
        try:
            result = subprocess.run(['bash', temp_script], 
                                  capture_output=True, text=True, check=True)
            return True
        except subprocess.CalledProcessError as e:
            print(f"Script execution failed: {e}")
            return False
        finally:
            if os.path.exists(temp_script):
                os.remove(temp_script)

def process_layer(layer_path):
    """Process a single layer directory"""
    requirements_file = os.path.join(layer_path, 'requirements.txt')
    
    if not os.path.exists(requirements_file):
        print(f"No requirements.txt in {layer_path}, skipping")
        return
    
    print(f"Building layer from requirements.txt in {layer_path}")
    
    # Determine script template based on platform
    if platform.system() == 'Windows':
        script_template = os.path.join(os.path.dirname(layer_path), 'windows_script.ps1')
        if not os.path.exists(script_template):
            script_template = 'windows_script.ps1'  # Try root directory
    else:
        script_template = os.path.join(os.path.dirname(layer_path), 'linux_script.sh')
        if not os.path.exists(script_template):
            script_template = 'linux_script.sh'  # Try root directory
    
    if os.path.exists(script_template):
        success = run_platform_script(layer_path, script_template)
        print(f"Script lambda_layer.py executed with result: {'Success' if success else 'Failed'}")
    else:
        print(f"Script template not found: {script_template}")

def main():
    """Main execution function"""
    deploy_layers = os.environ.get('DEPLOY_LAYERS', 'all')
    
    # Find all directories with requirements.txt files
    for root, dirs, files in os.walk('.'):
        if 'requirements.txt' in files:
            layer_path = root.replace('.\\', '').replace('./', '')
            
            # Skip root directory and cdk.out directories
            if layer_path == '.' or 'cdk.out' in layer_path:
                continue
            
            layer_name = layer_path.replace('/', '_').replace('\\', '_')
            
            # Check if layer should be deployed
            if deploy_layers != 'all' and deploy_layers != 'none':
                if layer_name not in deploy_layers.split(','):
                    continue
            elif deploy_layers == 'none':
                continue
            
            print(f"Processing layer found in: {layer_path}")
            process_layer(layer_path)

if __name__ == "__main__":
    main()