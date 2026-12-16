# Patient tracking board

The board lists open visits for one authorized unit in pages of 30. The latest documented priority sorts first and arrival time breaks ties. Every row shows operational information scoped to the unit. Clinical narrative requires the care-team detail view.

Filter by treating physician, assigned nurse, current treatment area, current space or overdue reassessment. Filters combine and reset pagination. **Refresh board** reloads the current page and filters. The API's `as_of` timestamp drives both the overdue filter and the workspace's elapsed-stay and reassessment indicators. The `area` query takes an exact area label from the unit's `areas/` list. The training command can group spaces using `--area`. Existing spaces with a blank area continue to appear in the board and in space filters.

The treating physician can see indicators for order items awaiting release in their Laboratory and radiology scopes and for requested or accepted encounter consultations. An assigned clinician can see whether they have an open observation task. These flags contain no result values or clinical narrative. Other board roles get the scoped operational fields. Housekeeping uses the separate space list.

The manager's report includes arrival-cohort time metrics and separate exceptional-departure counts. Historical board reconstruction and temporary-capacity declarations remain open.
