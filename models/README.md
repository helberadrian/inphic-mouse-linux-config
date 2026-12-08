# Models

Each file in this folder describes one mouse from the HS6219 series. INPHIC Mouse Linux Config lists contributed files first. The file name is not the identifier: the FWID inside the file is the value the mouse reports over 2.4G or USB, in hexadecimal.

```json
{
  "fwid": "0x00710139",
  "name": "INPHIC YC-CYBER",
  "vendor_name": "元创.赛博",
  "effects": [
    {"id": 1, "name": "Apagado"},
    {"id": 4, "name": "Neón"}
  ]
}
```

`name` is the name shown in the model list. `vendor_name` is the name the mouse itself reports. `effects` is optional. The window translates the standard effect ids into the selected language. A name in the file is used only when that id has no translation. To add a model, create another `.json` and check that the FWID matches the connected mouse.
