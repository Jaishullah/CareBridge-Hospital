# Pharmacy inventory ownership

The existing pharmacist review and dispense workflows own stock movement. Nursing links the dispense event and verifies its lot, campus, medicine, expiry and restriction flags. No stock movement is written during scheduling or administration. The regression suite checks quantity after dispensing and administration. Supply reconciliation across repeated prescriptions, returns and controlled-substance waste requires further integration.
