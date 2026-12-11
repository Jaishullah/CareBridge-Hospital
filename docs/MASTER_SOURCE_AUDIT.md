# Master source audit

Development checkpoint dated 11 December 2026 (Asia/Kabul).

The recursive inventory contains eight unique ZIPs and eleven documents. The additional unsuffixed EHR project archive listed in the master brief was unavailable. The supplied historical prompt names are Pasted text(8).txt and Pasted text(9).txt.

## Original inventory

| Relative path | Bytes | SHA-256 |
|---|---:|---|
| CareBridge-1.0.1-Project (1).zip | 11,643,861 | a9a87c7e96e97846b63e3418a0ace10303d3410524952b7cc9727c29ce380cff |
| EHR 1.2/CareBridge-1.2-EHR-Feature-Freeze.zip | 11,762,616 | 44da33f793f4787a1636c789916c0f44731f9ce8e69f87c17186f29efd42d891 |
| EHR 1.2/CareBridge-1.2-EHR-Project (1).zip | 11,756,895 | 0db35c1020a952809b31c86ca72fadae40a0416a401b1d1b1ed1b24f00598d84 |
| EHR 1.2/CareBridge-1.2-Freeze-Verification.md | 3,776 | 71792ce7c320267dd6f407c35c0fdbb5ef571df658e36597922821a814136eed |
| EHR 1.2/Pasted text(8).txt | 57,621 | ba1d09ee5e96bb3a4161b749be54e61135b03ea66d12cacacf05e3198f606fe7 |
| Emergency Department, 1.6/CareBridge-1.6-Emergency-50001.zip | 12,138,098 | 2cd6759507590f2c95d6e4b70936daf5a3454c7cd243e41491985491a8c59ae8 |
| Emergency Department, 1.6/CareBridge-1.6-Emergency-Gap-Report.pdf | 32,518 | 85453ab0611f25bbee3a217e636a8f2b12ce942ec7b818f8f251088e388088ac |
| Emergency Department, 1.6/CareBridge-1.6-Integration-Plan.md | 2,475 | c7bdec2b28cd31e0efd8b1637bbcf759d80ea8b38e76c1354524c97a4b5d220d |
| Emergency Department, 1.6/CareBridge-1.6-Remaining-Work-50001.pdf | 28,504 | 497dac079f7b04ac18cf8f0202f220c6fd67e0bd360ab1ecf140e0c49f546146 |
| Inpatient-Reviewed 1.3/CareBridge-1.3-Inpatient-Reviewed.zip | 11,836,583 | c59e0be318c6e56cc76259878d2c0df658708cdcab4308be2fb8f746280a6a6a |
| Inpatient-Reviewed 1.3/CareBridge-1.3-Requirements-Audit.md | 10,127 | c49f0a42262b1a977f7ee73abb569bf2a77906010b75e059f2e51863eecaeacb |
| Liboratory 1.1/CareBridge-1.1-Project(1).zip | 11,776,294 | ad622138050716c95039d76615d594cd90620ca85c446dc0f60ec9ff467c108e |
| Liboratory 1.1/CareBridge-1.1-Requirements-Audit.md | 5,265 | 3b522fc4db837fe556f194a83f0b83342c690f7704525ca3942227ea4988e9ce |
| Liboratory 1.1/CareBridge-1.1-Test-Report(1).md | 4,344 | 401779a5e6306e169b6a729dd2bdcee151c376d769c793fcc59366908301e776 |
| Liboratory 1.1/Pasted text(9).txt | 44,526 | eb2935ed96fc70aee0b07cfbbd6d777457696fd2f1cac37d0ac38c9a9e4e1ddc |
| Nursing 1.4.0/CareBridge-1.4-Completion-Prompt.pdf | 31,874 | b65f4bc1a0ee8e75074f5b58c6cacd8e6e99b70cf48e40b7266fc90fd8352a90 |
| Nursing 1.4.0/CareBridge-1.4-Nursing-30001.zip | 11,909,474 | 990aa8ca6a85cccc58b1f002838d4597eb985c9aaed24b86f5e6ce0e0b201a79 |
| Rediology, 1.5/CareBridge-1.5-Radiology-40001.zip | 11,977,317 | 99e58c8d87cdbdc655553a0e711e819e49631a3bb04f468b064af65aa676434c |
| Rediology, 1.5/CareBridge-1.5-Remaining-Work-Prompt.pdf | 32,048 | 2addedea8992e31bd76018d25b3d8665687675a853f176728bcfc84dbaaa900f |

## Migration lineage

| Archive | Identical migrations in 50001 | Historical migration files absent at 50001 |
|---|---:|---|
| CareBridge-1.0.1-Project (1).zip | 9/9 | None |
| CareBridge-1.2-EHR-Feature-Freeze.zip | 16/16 | None |
| CareBridge-1.2-EHR-Project (1).zip | 16/16 | None |
| CareBridge-1.6-Emergency-50001.zip | 38/38 | None |
| CareBridge-1.3-Inpatient-Reviewed.zip | 20/20 | None |
| CareBridge-1.1-Project(1).zip | 10/13 | 0002_quality_records_and_due_time.py, 0003_optional_policy_windows.py |
| CareBridge-1.4-Nursing-30001.zip | 24/24 | None |
| CareBridge-1.5-Radiology-40001.zip | 30/30 | None |

All eight ZIPs passed CRC checks. The initial extraction matched 519 archived files byte for byte. Baseline Git commit d7b03546004b47bf244f3d22d72b23a504949ef4 records versioned source. The original build bundle remains in the ZIP.

The supplied Laboratory 6001 and integrated builds share the original laboratory.0001 bytes. Their independent care.0008 migrations use the same name with different role choices. The integrated care.0011 includes the Laboratory roles. The active copy now preserves both Laboratory quality migrations and the encounter migration, with an explicit merge migration.

The baseline pubspec and bundled Web metadata identify 1.6.0+50001. Several Markdown files describe earlier builds. Treat their test results as historical.

Django routes include hospital, identity, pharmacy, EHR, laboratory, radiology, inpatient, nursing and emergency. Flutter provides workspaces for each domain. Per-workflow current evidence remains in progress.
