# Copyright (c) 2025 PAL Robotics. All rights reserved.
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

from collections import UserDict
from enum import Enum
import yaml
import json
import xml.etree.ElementTree as ET
from pathlib import Path

USE_AMENT_INDEX = False
try:
    import ament_index_python as aip
    USE_AMENT_INDEX = True
except ImportError:
    print("Warning: ament_index_python not found, cannot automatically list "
          "installed components. I will instead search for packages in the "
          "current directory only.")


class ComponentType(Enum):
    SKILL = "skill"
    TASK = "task"
    MISSION = "mission"
    APP = "app"
    PERCEPT = "percept"


class Component(UserDict):
    """
    A class to represent a component (skill, task, mission) with its manifest.

    Inherits from UserDict to allow dot notation access to the dictionary keys.
    """

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

    def __getattr__(self, item):
        return self.__getitem__(item)


def get_manifests(pkg_name) -> tuple[list[tuple[str, dict]], list[tuple[str, str, str]]]:
    """
    Return the manifest of a package, if it exports a skill, task or mission.

    :param pkg_name: the name of the package
    :returns: a list of tuples (type of component, manifest dictionary)
    """
    manifests = []
    implements = []

    if USE_AMENT_INDEX:
        path = aip.get_package_share_path(pkg_name)
    else:
        path = Path.cwd() / pkg_name

    package_xml = path / 'package.xml'
    if not package_xml.exists():
        return ([], [])

    tree = ET.parse(package_xml)
    root = tree.getroot()
    export = root.find('export')
    if export is not None:
        for type in ComponentType:
            components = export.findall(type.value)
            for res in components:
                content_type = res.attrib.get('content-type', 'json')
                content = res.text
                if not content.strip():
                    print(f"Error while reading the manifest of {type} {pkg_name} "
                          f"({package_xml}): empty manifest! Skipping.")
                    continue
                if content_type == 'json':
                    try:
                        manifest = json.loads(content)
                        manifests.append((type.value, manifest))
                    except json.decoder.JSONDecodeError as jde:
                        print(f"Error while reading the manifest of {type} {pkg_name} "
                              f"(from {package_xml}): {jde}. Skipping.")
                        continue
                elif content_type == 'yaml':
                    try:
                        manifest = yaml.safe_load(content)
                    except yaml.YAMLError as ye:
                        print(f"Error while reading the manifest of {type} {pkg_name} "
                              f"(from {package_xml}): {ye}. Skipping.")
                        continue
                    manifests.append((type.value, manifest))
        implements_tags = export.findall('implements')
        for imp in implements_tags:
            imp_type = imp.attrib.get('type')
            if imp_type not in [ct.value for ct in ComponentType]:
                print(f"Warning: unknown component type '{imp_type}' in "
                      f"implements tag of package {pkg_name}. Skipping.")
                continue
            imp_pkg = imp.attrib.get('package', pkg_name)
            imp_id = imp.attrib.get('id')
            implements.append((imp_type, imp_pkg, imp_id))

    return manifests, implements


def get_components(type: ComponentType | None = None):
    """
    Return the list of mission/tasks/skills installed in the system.

    Process:

    1. using ament_index, get the list of all installed packages
    2. parse each of their package.xml
    3. check if they export a <mission>, <skill> or <task>, and find the ones
    matching the required dependencies
    4. return the list of package dependencies, with their manifests.

    :param type: the type of component to look for. If None, return all components.
    """
    components = []
    implementations = {}

    if USE_AMENT_INDEX:
        pkg_list = aip.get_resources("packages").items()
    else:
        # Fallback: look for packages in the current directory only
        pkg_list = [(p.name, str(p))
                    for p in Path.cwd().iterdir() if (p / 'package.xml').exists()]

    for pkg, _ in pkg_list:
        manifests, implements = get_manifests(pkg)
        for c_type, manifest in manifests:
            if manifest and (type is None or c_type == type.value):
                if "id" not in manifest:
                    print(
                        f"Error: missing 'id' in manifest of {c_type} in {pkg}. Skipping.")
                    continue

                manifest["from_package"] = pkg
                manifest["component_type"] = c_type
                if "primary_domain" not in manifest:
                    if "functional_domains" not in manifest:
                        manifest["functional_domains"] = ["other"]
                    manifest["primary_domain"] = manifest["functional_domains"][0]
                components.append(Component(**manifest))

        for component in implements:
            implementations.setdefault(component, []).append(pkg)

    # iterate over all the component implementations found
    # and add the 'implemented_by' field to the manifest
    for (c_type, c_pkg, c_id), impl_pkgs in implementations.items():
        for component in components:
            if (component.component_type == c_type and
                    component.id == c_id and
                    component.from_package == c_pkg):
                component['implemented_by'] = impl_pkgs

    return components


def get_skills():
    """Return the list of skills installed in the system."""
    return get_components(ComponentType.SKILL)


def get_tasks():
    """Return the list of tasks installed in the system."""
    return get_components(ComponentType.TASK)


def get_missions():
    """Return the list of missions installed in the system."""
    return get_components(ComponentType.MISSION)


def get_apps():
    """Return the list of apps installed in the system."""
    return get_components(ComponentType.APP)


def get_percepts():
    """Return the list of percepts installed in the system."""
    return get_components(ComponentType.PERCEPT)


if __name__ == "__main__":

    print("Components installed in the system:")
    for c in get_components():
        print("\n")
        print(f"- {c.component_type} '{c.id}' (from package '{c.from_package}'):")
        for k, v in c.items():
            print(f"  {k}: {v}")
