^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
Changelog for package ament_archlint
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

1.3.0 (2025-09-10)
------------------
* ament_auto_package now requires USE_SCOPED_HEADER_INSTALL_DIR
* Contributors: Séverin Lemaignan

1.5.1 (2025-11-04)
------------------
* [ament_archlint] default_interface_path is now required; add it to test
* Contributors: Séverin Lemaignan

1.5.0 (2025-11-04)
------------------

1.4.0 (2025-11-03)
------------------
* add tests for the percept validation
* extend ament_archlint to validate any type of architecture element
  If package.xml exports an element '<element>' and
  'element.schema.json' exists in architecture_schemas, it will be
  validated.
* 1.3.0
* Update changelogs
* Improve code robustness
  While here, update documentation example code to reflect that
  ament_auto_package now requires USE_SCOPED_HEADER_INSTALL_DIR
* Contributors: Séverin Lemaignan

1.2.0 (2025-06-25)
------------------
* fix reporting of malformed JSON/YAML
* support validating manifests in YAML
* Contributors: Séverin Lemaignan

1.1.0 (2025-06-23)
------------------

1.0.0 (2025-06-18)
------------------
* {skilllint -> archlint}
* Contributors: Séverin Lemaignan

0.3.1 (2025-06-18)
------------------
* skillint python: look recursively for package.xml files
* Contributors: Séverin Lemaignan

0.3.0 (2025-02-13)
------------------
* update manifest to cover visual programming needs
* Contributors: Séverin Lemaignan

0.2.0 (2025-01-15)
------------------
* add unittests for validate_manifest
* create ament_archlint and ament_cmake_archlint to integrate skill manifest checking to ament test
* Contributors: Séverin Lemaignan
