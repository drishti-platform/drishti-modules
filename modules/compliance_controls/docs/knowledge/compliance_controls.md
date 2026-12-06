# Compliance controls

Obligations, controls, control tests, attestations, findings and evidence references

## Kinds

- **Obligation** (`CMPOB`, kind `cc-obligation`): A regulatory or policy obligation with its source, jurisdiction, owner and category.
- **Control** (`CMPCT`, kind `cc-control`): A control that meets an obligation, with its type, frequency, owner, automation and the risk level as assessed.
- **Control test** (`CMPTS`, kind `cc-test`): A test of a control with its result, sample and exceptions; the reviewer is a different person from the tester.
- **Finding** (`CMPFN`, kind `cc-finding`): A weakness found in a control test, with severity, owner, due date and remediation status.
- **Attestation** (`CMPAT`, kind `cc-attestation`): An owner's statement that a control worked for a period, and whether it was accepted.
- **Control evidence** (`CMPEV`, kind `cc-evidence`): A reference to the evidence of a test: its type, storage reference and hash (the item itself is not in the lake).

## Glossary

- **Obligation**: A requirement from a regulation or policy.
- **Control**: An activity that meets an obligation or reduces a risk.
- **Preventive control**: A control that stops a failure; a detective one finds it, a corrective one repairs it.
- **Control test**: A check that a control works, on a sample.
- **Finding**: A weakness a test found.
- **Attestation**: An owner's signed statement that a control worked in a period.
- **Evidence**: What a test result rests on.
