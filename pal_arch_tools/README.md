pal_arch_tools
==============

This repository contains a collection of Python tools designed to
facilitate the development, testing, and deployment of applications on the PAL
architecture.

## Retrieving archtecture components installed in the system

To retrieve the architecture components installed in your system, you can use the following:

```python
from pal_arch_tools import get_components
# or alternatively,
# from pal_arch_tools import get_skills, get_percepts, get_tasks...

components = get_components()

for component in components:
    print(component)
```

Each component object exposes its manifest attributes as properties. For example:

```python
from pal_arch_tools import get_skills
skills = get_skills()
for skill in skills:
    print(f"Skill ID: {skill.id}, interface: {skill.interface}")
    # etc.
    #
    # see: https://gitlab.pal-robotics.com/interaction/architecture_schemas/
    # for the list of possible attributes.
```

In addition, each component exposes:

- `.component_type`: the type of the component (e.g., 'skill', 'percept', 'task',
  etc)
- `.from_package`: the name of the package providing the component _definition_
- `.implemented_by`: the list of packages _implementing_ the component
- `.functional_domains`: the functional domains of the component if specified 
  in the manifest, else `['other']`
- `.primary_domain`: the primary domain of the component (if any, else either
  the first functional domain, or `other` if none specified)

