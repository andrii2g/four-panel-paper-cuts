# Four Panel Paper Cuts

Divide one 8×8 board into four rectangles. Every piece must contain exactly one red circle and one blue diamond.

![Puzzle in progress with two cuts left and a dashed line previewing a cut in the selected rectangle](docs/screenshots/playing.png)

## Play

Run with Python and Tkinter installed.

```sh
python paper_cuts.py
```

1. Select a rectangle by clicking it or using the **Piece** menu.
2. Click an interior grid line or use the **Cut line** menu. The dashed preview runs edge to edge on the selected piece.
3. Press **Cut** to commit. You have three cuts. **Undo** or `Ctrl+Z` restores the last piece and gives back one cut.

The opening cut determines which marks can still end up together. Every later cut subdivides one piece, so it can never move a mark across an earlier cut.

## Verify the level

```sh
python -m unittest discover -s tests -v
```

The tests check the rules and all 6,496 legal three-cut sequences. Exactly two sequences solve the board, and both produce the same four rectangles.

<details>
<summary>Reference solution</summary>

Cut between columns D and E. Cut the left piece between rows 3 and 4 and the right piece between rows 5 and 6, in either order.

![Solved board with one red circle and one blue diamond in each of the four rectangles](docs/screenshots/solved.png)

</details>

The cutting rule comes from the guillotine cutting stock problem. [MacLeod et al., *An algorithm for the 2D guillotine cutting stock problem*](https://doi.org/10.1016/0377-2217(93)90196-T)
