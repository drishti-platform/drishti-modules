# SA-CVA sample

SAMPLE: SA-CVA and reduced BA-CVA capital under OSFI CAR 2027 Chapter 8, a module written entirely in Python and the template for new ones

## Kinds

- **CVA sensitivities** (`CVASN`, kind `cva-sensitivities`): The supplied sensitivities of the CVA and of its eligible hedges to the SA-CVA risk factors, one row per factor, netting set and source.
- **CVA exposures** (`CVAEX`, kind `cva-exposures`): The exposure at default, effective maturity, sector and credit quality of each netting set, as the BA-CVA reads them.
- **SA-CVA capital** (`SACVA`, kind `sacva-capital`): The SA-CVA capital of one business date under OSFI CAR 2027 Chapter 8: the total, each risk class, each bucket (K_b, S_b) and each factor (weighted sensitivities).
- **BA-CVA capital** (`BACVA`, kind `bacva-capital`): The reduced BA-CVA capital of one business date under OSFI CAR 2027 Chapter 8: each counterparty's stand-alone CVA and the total.

## Glossary

- **SA-CVA**: The standardised approach to CVA risk: capital from the sensitivities of the CVA and of its hedges to prescribed risk factors, weighted, correlated and summed.
- **BA-CVA**: The basic approach to CVA risk: capital from each counterparty's stand-alone CVA, its supervisory weight, exposure, maturity and a 50 percent correlation. Only the reduced version is here.
- **Weighted sensitivity**: A sensitivity times the risk weight of its factor; for the CVA minus the same for the hedges.
- **Bucket capital K_b**: The square root of the weighted sensitivities squared and cross-multiplied by their correlations, plus one percent of the hedges' own squares.
- **EAD**: Exposure at default of a netting set, as computed for counterparty credit risk capital.
