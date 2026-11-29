def load_python_module(filename):
    # Esto asegura que busque en la carpeta 'scripts' relativa a donde está este script
    ruta_absoluta = ROOT_DIR / filename
    
    if not ruta_absoluta.exists():
        print(f"Error: El archivo {ruta_absoluta} no existe.")
        return None

    module_name = ruta_absoluta.stem # Toma el nombre sin .py
    spec = importlib.util.spec_from_file_location(module_name, str(ruta_absoluta))
    
    if spec is None:
        print("Error: No se pudo crear el spec (¿formato de archivo incorrecto?)")
        return None

    modulo = importlib.util.module_from_spec(spec)
    
    # 2. Registrarlo en el sistema de módulos
    sys.modules[module_name] = modulo
    
    # 3. Ejecutar el código del archivo
    spec.loader.exec_module(modulo)
    
    return modulo


def Eprocs():
    for i in procs:
        if i[0]==1:i[1].update(call)
        elif i[0]==0:pass
        else:print(f"[ Sheduler ] state: {i[0]}")
