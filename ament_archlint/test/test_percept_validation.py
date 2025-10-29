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

from pathlib import Path
import tempfile

from ament_archlint.validate import validate_manifest

import ament_index_python.packages
# get path to percept manifest schema
pkg_path = ament_index_python.packages.get_package_share_directory(
    "architecture_schemas")
schemas_path = Path(pkg_path)


def test_invalid_file():

    # write a well-formed XML file with a <percept> tag, but invalid JSON content
    with tempfile.NamedTemporaryFile(mode='w', suffix=".xml", delete=False) as f:
        f.write(
            '<package format="2">\n  '
            '<export>\n    '
            '<percept>invalid json</percept>\n  '
            '</export>\n</package>')
        f.close()
        report = validate_manifest(Path(f.name), schemas_path)
        assert report == [(f.name, [
                           {'percept': 'unknown',
                            'message': 'Expecting value: line 1 column 1 (char 0)'}])]


def test_invalid_manifest():

    # invalid content-type
    with tempfile.NamedTemporaryFile(mode='w', suffix=".xml", delete=False) as f:
        f.write(
            '<package format="2">\n  '
            '<export>\n    '
            '<percept content-type="klingon">{"id": "percept1"}</percept>\n  '
            '</export>\n</package>')
        f.close()
        report = validate_manifest(Path(f.name), schemas_path)
        assert len(report[0][1]) != 0

    # invalid JSON
    with tempfile.NamedTemporaryFile(mode='w', suffix=".xml", delete=False) as f:
        f.write(
            '<package format="2">\n  '
            '<export>\n    '
            '<percept>{"ide: "percept1"}</percept>\n  '
            '</export>\n</package>')
        f.close()
        report = validate_manifest(Path(f.name), schemas_path)
        assert len(report[0][1]) != 0

    # invalid JSON 2
    with tempfile.NamedTemporaryFile(mode='w', suffix=".xml", delete=False) as f:
        f.write(
            '<package format="2">\n  '
            '<export>\n    '
            '<percept content-type="json">{"ide: "percept1"}</percept>\n  '
            '</export>\n</package>')
        f.close()
        report = validate_manifest(Path(f.name), schemas_path)
        assert len(report[0][1]) != 0

    # invalid YAML
    with tempfile.NamedTemporaryFile(mode='w', suffix=".xml", delete=False) as f:
        f.write(
            '<package format="2">\n  '
            '<export>\n    '
            '<percept content-type="yaml">\n'
            '  ide: percept1"\n'
            '</percept>\n  '
            '</export>\n</package>')
        f.close()
        report = validate_manifest(Path(f.name), schemas_path)
        assert len(report[0][1]) != 0

    # missing id
    with tempfile.NamedTemporaryFile(mode='w', suffix=".xml", delete=False) as f:
        f.write(
            '<package format="2">\n  '
            '<export>\n    '
            '<percept>{"ide": "percept1"}</percept>\n  '
            '</export>\n</package>')
        f.close()
        report = validate_manifest(Path(f.name), schemas_path)
        assert len(report[0][1]) != 0

    # invalid id
    with tempfile.NamedTemporaryFile(mode='w', suffix=".xml", delete=False) as f:
        f.write(
            '<package format="2">\n  '
            '<export>\n    '
            '<percept>{"ide": "percept/1"}</percept>\n  '
            '</export>\n</package>')
        f.close()
        report = validate_manifest(Path(f.name), schemas_path)
        assert len(report[0][1]) != 0

    # missing description
    with tempfile.NamedTemporaryFile(mode='w', suffix=".xml", delete=False) as f:
        f.write(
            '<package format="2">\n  '
            '<export>\n    '
            '<percept>{"id": "percept1", '
            '"type": "event", '
            '"datatype": "data1", '
            '"interface": "topic"}</percept>\n  '
            '</export>\n</package>')
        f.close()
        report = validate_manifest(Path(f.name), schemas_path)
        assert len(report[0][1]) != 0

    # invalid interface
    with tempfile.NamedTemporaryFile(mode='w', suffix=".xml", delete=False) as f:
        f.write(
            '<package format="2">\n  '
            '<export>\n    '
            '<percept>{"id": "percept1", '
            '"type": "event", '
            '"description": "nice desc", '
            '"datatype": "data1", '
            '"interface": "telepathy"}</percept>\n  '
            '</export>\n</package>')
        f.close()
        report = validate_manifest(Path(f.name), schemas_path)
        assert len(report[0][1]) != 0

    # incompatible type and interface
    with tempfile.NamedTemporaryFile(mode='w', suffix=".xml", delete=False) as f:
        f.write(
            '<package format="2">\n  '
            '<export>\n    '
            '<percept>{"id": "percept1", '
            '"type": "event", '
            '"description": "nice desc", '
            '"datatype": "action", '
            '"interface": "telepathy"}</percept>\n  '
            '</export>\n</package>')
        f.close()
        report = validate_manifest(Path(f.name), schemas_path)
        assert len(report[0][1]) != 0

    with tempfile.NamedTemporaryFile(mode='w', suffix=".xml", delete=False) as f:
        f.write(
            '<package format="2">\n  '
            '<export>\n    '
            '<percept>{"id": "percept1", '
            '"type": "query", '
            '"description": "nice desc", '
            '"datatype": "topic", '
            '"interface": "telepathy"}</percept>\n  '
            '</export>\n</package>')
        f.close()
        report = validate_manifest(Path(f.name), schemas_path)
        assert len(report[0][1]) != 0


def test_valid_file():

    # write a well-formed XML file with no <percept> tags and test it
    with tempfile.NamedTemporaryFile(mode='w', suffix=".xml", delete=False) as f:
        f.write('<package format="2">\n</package>')
        f.close()
        report = validate_manifest(Path(f.name), schemas_path)
        assert report == [(f.name, [])]

    # write a well-formed XML file with a <percept> tag and valid JSON content
    with tempfile.NamedTemporaryFile(mode='w', suffix=".xml", delete=False) as f:
        f.write(
            '<package format="2">\n  '
            '<export>\n    '
            '<percept>'
            '{ '
            ' "id": "head_front_camera_rgb", '
            ' "type": "query",  '
            ' "description": "RGB video stream from the main robot camera", '
            ' "interface": "parameter", '
            '  "datatype": "sensors_msgs/CompressedImage", '
            '  "default_interface_path": "/head_front_camera/rgb/color_raw/compressed" '
            '} '
            '</percept>\n  '
            '</export>\n</package>')
        f.close()
        report = validate_manifest(Path(f.name), schemas_path)
        assert report == [(f.name, [])]


if __name__ == '__main__':
    test_invalid_file()
    test_valid_file()
    print('All tests passed')
