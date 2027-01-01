# The wood colors

`build.py` draws the wood photos for doors and frames: the rings of a tree, cut into a sheet, with fibers and pores. Every picture shows a whole door of 95.6 x 212.3 cm, so nothing repeats. All pictures are our own, so there is no license to pay.

It needs the same Python as [tools/room](../room/README.md). In the project folder:

```bash
~/inwinn-room/bin/python tools/wood/build.py
```

This saves all woods in `backend/design/colors/`. To change a color or add one, edit the list `WOODS` in `build.py`. Then run the command in [tools/web-assets](../web-assets/README.md). A new wood also needs a row in the table `woods`.
