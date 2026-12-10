# Web integration checks

A fresh PostgreSQL 16.2 test database was initialized and migrated. Django loaded 100 departments and 624 fictional physicians. A real HTTP client connected to the local development server and verified the public directory counts. It registered a synthetic patient, acquired an HttpOnly session cookie, submitted an available appointment slot with the CSRF token, read the returned reference from the patient history and cancelled the request. All these assertions passed.

Headless Chromium loaded the compiled app from Django. The physician and department screens displayed data from PostgreSQL. The first page of each directory contained 24 records, with totals of 624 and 100 respectively. Chromium exposed the first physician name and department count in its accessibility tree and reported zero uncaught JavaScript errors. An external Flutter fallback font request failed in the restricted test environment. The theme fonts are bundled locally.
