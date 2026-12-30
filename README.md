# Studio Tree Check

Find ambiguous instance names and missing reference targets before sharing a Roblox Studio model. Get a list of scripts to review without executing them. Everything runs locally using Python 3.9+ and the standard library.

## Try it

Download and unzip the repository. In that folder run:

    python3 treecheck.py example.rbxmx

    example.rbxmx: instances=3, scripts=1, warnings=2
      ModuleScript at '/Lobby/Doors'
      Duplicate sibling name at '/Lobby/Doors'
      Missing target 'D' for '/Lobby/Doors'.'Value'

The example is a deliberately broken XML fixture. Rename the first Doors to Controller and change the Ref target from D to B. Run again to see zero warnings. The script stays in the inventory.

## Check your own files

Save a copy in Roblox XML format, then pass one or more paths:

    python3 treecheck.py "My Place.rbxlx" Vehicle.rbxmx

Exit codes: 0 for no warnings, 1 for findings, 2 for input errors. Input errors take priority. Files are never modified.

Duplicate names can be intentional. References outside a partial export can look missing. Repeated referent IDs are reported separately. Script listings do not assess safety. Use trusted, reasonably sized UTF-8 XML exports only. The checker loads each file into memory. Binary .rbxl and .rbxm files are unsupported.

## Contribute

Run `python3 -m unittest -v` before submitting changes. For a false positive, share a minimal fake XML example and the expected result. Keep private game files out of issues.
