# Classic journey diagrams

One flowchart per classic journey page in `../journeys/` (20 diagrams: `cl-01` to `cl-04`, `cl-adm-01`, `cl-evt-01` to `cl-evt-09`, `cl-mm-01`, `cl-mm-02`, `cl-s-01`, `cl-s-03`, `cl-s-04`, `cl-set-02`). Kept separate from the FlexPlus diagrams in `../../journey-diagrams/`; nothing here changes them.

Each diagram shows only what its journey page states: the variant and the FlexPlus counterpart, preconditions, the ordered steps (several paths shown as branches), outcomes, constraints, the classic-vs-FlexPlus differences, recorded conflicts, and open questions. Verbatim quotes stay on the journey pages.

## Rebuild
```
python3 gen.py            # journey pages -> src/*.body (generated, do not edit by hand)
./build.sh --render       # src/*.body -> *.mmd -> *.png (needs Node; uses @mermaid-js/mermaid-cli)
```
If a journey page changes, rerun both commands. If the generator output is wrong for a page, fix `gen.py` or the page, not the diagram.
