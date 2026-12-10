# Source and dependency audit

The reviewed 1.3 foundation contains care (patients, appointments, campuses and pharmacy), identity (MFA/session controls), ehr (encounters, authored entries and nursing relationships), pharmacy_ops (procurement and inventory) and inpatient (wards, beds, stays, placement and transfers). The recovery archive already contained nursing workforce, assessment, medication and Flutter code. Version 1.4 extends that copy. Historical application migrations were retained. Flutter uses the existing Riverpod API client, Dio transport, GoRouter dashboard and Material components. Nursing shares previously implemented patient and clinician identities. Django uses PostgreSQL transactions and DRF scoped reads and explicit command actions.

Recovery ZIP SHA-256: 4b748f30ef9f339312df223c485e16a3cc9dd2e56a1acdb3909100a3bab02b90. Reviewed 1.3 SHA-256: c59e0be318c6e56cc76259878d2c0df658708cdcab4308be2fb8f746280a6a6a.

Android application ID org.carebridge.hospital, minimum SDK 24. Flutter version 1.4.0+30000 exceeds reviewed 1.3 code 20000 and Laboratory 1.1 code 6001. APK signing and update installation require the compatible historical signer and device testing.
