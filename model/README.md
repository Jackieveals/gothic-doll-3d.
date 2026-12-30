# Blender model file

The binary .blend file is stored as six ordered Base64 text parts in `parts/` to keep each Git object at a manageable size.

After cloning the repository, rebuild the native file by running:

```bash
python scripts/assemble_model.py
```

The output will be `model/Персонаж_12.blend`. Open it with Blender 3.4.1.
