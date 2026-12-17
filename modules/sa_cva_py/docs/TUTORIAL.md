<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# sa_cva_py: tutorial (SAMPLE)

> Version 0.1.0. About 15 minutes. Each step shows the command and what you should see. Synthetic data.

## Step 1. See what the module holds

```
cd modules/sa_cva_py/python
python -m sa_cva kinds
```

You should see the two capital kinds with their columns and the two input kinds.

## Step 2. Compute the capital of a day

```
python -m sa_cva capital --day 2026-12-04
```

You should see the SA-CVA total with its five classes (CCS delta, FX delta, FX vega, IR delta, IR vega) and the reduced BA-CVA capital of 40 counterparties.

## Step 3. Read the working

```
python -m sa_cva explain --day 2026-12-04 --class FX
```

Each bucket shows its weighted sensitivities, K_b and S_b. A bucket whose `S_b` line ends in `(capped)` had a net weighted sensitivity larger than K_b.

## Step 4. Change a parameter and see it move

Copy `packs/sa_cva_py/config/sacva-parameters.yaml`, change a value (for example the FX delta weight 0.11), and pass the copy to the engine as the `parameters-file` option. The file refuses a value
without an OSFI paragraph and an entry it does not know, in words. Put the parameter file under review like any data.

## Step 5. Make your own module from this one

```
python tools/modgen.py new --from sa_cva_py --id my_capital_py
```

The copy has its own ids, package and engine class names and passes `tools/test_module_layout.py` and `tools/conformance.py`. Replace the maths in `python/<package>/maths.py` with yours.
