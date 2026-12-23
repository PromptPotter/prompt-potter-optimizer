# r24i: a read is a row, asked at its address from every door (interim)

BASE `8b96bc984` (`9dc731579` + r24g's `4477109ec`, `4e13fb290~1`, `4e13fb290`; the one conflict was `BASELINE.package_lines`). `gate.py --changed` there: green but the known `test_a_waiting_send_names_holds_that_were_open`.

**Link 1 is proven** (h2's link 3 may stand on it): `def read_at` is at `1749106d6` (`wip/r24i`), in `application/read_params.py`. `read_at(address)` takes the address without `/api/v1`, refuses an unknown path or a POST row (`NotFoundError`) and a bad field (`OperatorInputError`). It does not refuse a `host=False` row, a stream or a file: the door does. Round trip: every GET row, bare and full, equal, and the text equals the browser's encoding. `gate.py --changed` green but the known red.
