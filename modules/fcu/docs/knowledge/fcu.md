# Financial crime unit

Investigations, subjects, evidence, link analysis, decisions and regulator reporting of a financial crime unit

## Kinds

- **Investigation** (`FCUIN`, kind `fcu-investigation`): A financial-crime investigation with its type, lead, priority and outcome; it may start from an AML case or a fraud alert.
- **Subject** (`FCUSB`, kind `fcu-subject`): A person, entity, account or device involved in an investigation, with its role.
- **Entity link** (`FCULK`, kind `fcu-entity-link`): A supplied link between two subjects (owns, pays, shares a device ...), the edge of the link graph.
- **Evidence item** (`FCUEV`, kind `fcu-evidence`): An item of evidence with its hash, custodian and storage reference (the item itself is not in the lake).
- **Investigation task** (`FCUTK`, kind `fcu-task`): A work item of an investigation with its assignee and due date.
- **Investigation decision** (`FCUDC`, kind `fcu-decision`): A decision on an investigation made by one person and checked by another (four eyes).
- **Regulator report** (`FCURG`, kind `fcu-regulator-report`): A report to a regulator or authority with its due date, filing state and the reference returned.

## Glossary

- **Matter**: An investigation of the unit.
- **Subject**: A person, entity, account or device in a matter.
- **Link**: A supplied edge between two subjects, with a type and a strength.
- **Evidence**: An item with a hash and a custodian; the register holds a reference, not the item.
- **Four eyes**: A decision made by one person and checked by a different one.
- **Regulator report**: A report filed with a regulator or authority.
- **Chain of custody**: The record of who held an evidence item and when.
