# Master architecture

Flutter uses Material 3, Riverpod, GoRouter and Dio. The Web application and Django API share an origin during local operation. Android uses the existing native transport and secure session storage. Django applications share PostgreSQL, the staff and patient user model, hospital locations and session-based authentication. Privileged authentication is handled through the identity application.

Clinical chart and encounter ownership sit in EHR. Laboratory owns specimens, results and reports. Radiology owns imaging orders, examinations and report release. Care and pharmacy operations own prescriptions and stock. Nursing owns actual administration and nursing shifts. Inpatient owns admission and physical bed placement. Emergency owns its temporary identity link, duty and visit coordination. Preserve these source-of-record boundaries and link through shared identifiers and domain services.
