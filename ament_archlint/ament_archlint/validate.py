#!/usr/bin/env python3

# Copyright 2025 PAL Robotics
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import json
import yaml
from jsonschema import validate
import xml.etree.ElementTree as ET
import argparse
from pathlib import Path

try:
    import ament_index_python.packages
except ImportError:
    print("ament_index_python not found. Required to locate the architecture schema.")
    exit(1)


def validate_manifest(path: Path, schemas_path: Path):

    report = []

    print(f"Loading schemas from {schemas_path}...")

    # iterate over all the <type>.schema.json files in the schemas_path,
    # load the corresponding json, and store the validation schema in a dictionary
    if not schemas_path.exists():
        print('Schemas path not found. Exiting.')
        return report
    schema_files = list(schemas_path.glob('*.schema.json'))
    schemas = {}
    for schema_file in schema_files:
        with open(schema_file) as f:
            schemas[schema_file.stem.split(".")[0]] = json.load(f)
    print(f"Loaded {len(schemas)} schemas: {', '.join(schemas.keys())}")

    print(f"Validating {path}:")

    if not path.exists():
        print('File not found')
        report.append(
            (f'{path}', [{'category': 'unknown', 'message': 'File not found'}]))
        return report

    # 'elem_type' are eg skills, percepts, tasks, functions...
    for elem_type in schemas.keys():

        if path.suffix == '.xml':

            # Parse the XML
            try:
                tree = ET.parse(path)
                root = tree.getroot()
            except ET.ParseError as e:
                print('Error parsing XML file')
                report.append(
                    (f'{path}', [{'category': 'unknown',
                                  'message': f'Error parsing XML file: {e}'}]))
                return report

            # Find all <component> tags inside <export> tags
            tags = root.findall(f".//export/{elem_type}")

            elems = []
            for tag in tags:
                content_type = tag.attrib.get('content-type', 'json')
                text = tag.text if tag.text else ''
                try:
                    if content_type == 'json':
                        elems.append(json.loads(text))
                    elif content_type == 'yaml':
                        elems.append(yaml.safe_load(text))
                    else:
                        raise ValueError(
                            f'Unsupported content type: {content_type}')
                except Exception as e:
                    print(f'Error validating {path}. Malformed {content_type} in '
                          f'<{elem_type}> tag')
                    report.append(
                        (f'{path}', [
                            {elem_type: tag.attrib.get('id', 'unknown'),
                             'message': str(e)}]))
                    print(e)
            if report:
                return report

        elif path.suffix == '.json':
            with open(path) as f:
                elems = json.loads(f.read())
        else:
            print('Unsupported file type')
            report.append(
                (f'{path}', [{'category': 'unknown', 'message': 'Unsupported file type'}]))
            return report

        if not elems:
            print(f'No {elem_type}s found')
            # report.append((f'{path}', []))
            # return report

        # Extract the JSON content from each <elem_type> tag
        for elem in elems:
            try:
                validate(elem, schemas[elem_type])
                print(f'\t- {elem_type} <{elem["id"]}>: OK')
                report.append((f'{path}', []))
            except Exception as e:
                print(f'Error validating {path}')
                report.append(
                    (f'{path}', [
                        {elem_type: elem["id"] if "id" in elem else "unknown",
                         'message': str(e)}]))
                print(e)

    if not report:
        print('\t- No architecture component found')
        report.append((f'{path}', []))
    return report


if __name__ == "__main__":

    ap = argparse.ArgumentParser()
    ap.add_argument("pkgs", nargs='+',
                    help="ROS 2 package names, or direct JSON manifest to validate")

    args = ap.parse_args()

    pkg_path = ament_index_python.packages.get_package_share_directory(
        "architecture_schemas")
    schemas_path = Path(pkg_path)

    for package in args.pkgs:
        if package.endswith('.json'):
            validate_manifest(Path(package), schemas_path)
            print()
        if package.endswith('.xml'):
            validate_manifest(Path(package), schemas_path)
            print()
        else:
            package_path = ament_index_python.packages.get_package_share_directory(
                package)
            pkg = Path(package_path) / "package.xml"
            validate_manifest(package, schemas_path)
            print()
