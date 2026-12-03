# Projet

- by: `jon`

## what is mgme

- The mgme is a game engine, maked by a ¿one? person.

# warning

- los assets de las imagenes originales, sí se implementan pero son su licencia original.

# roadmap

1. protocolo en proceso.
```text
protocolo base; bloque:
0x0000-0x0000 1 byte: check 0x00 -> read 0x01 -> it's been read
0x0001-0x00FF 255 byte: data
```
- Y por cada programa, 2 bloques o 3 dependiendo del protocolo medio, stdin y stdout con su id que se calcula da lugar al address del bloque en el archivo.
1. Flag stdin; Bloque stdin
2. Flag stdout; Bloque stdout
- Ya se esta programando en producción(main) pero todabia en alfa, lo podeis encontrar en `src/protoX.py`.

2. E pensado en que voy a añadir c/c++ a /src/muduls/rendr
- pues es muy pesado para python y la cpu, generar graficos mediante este medio, asi que e decidido que en alguna actualización, poner c/c++ en aquellos sitios que los calculos sí importan.
