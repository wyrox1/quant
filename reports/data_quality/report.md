# Data Quality Report

## Summary
- Total Issues: 2
- Errors: 1
- Warnings: 1
- Info: 0

## Issues by Check
| check_name | severity | count |
| --- | --- | --- |
| date_gap | WARNING | 1 |
| required_columns | ERROR | 1 |

## Sample Issues
| symbol | date | check_name | severity | message | value |
| --- | --- | --- | --- | --- | --- |
|  |  | required_columns | ERROR | missing required column: source | source |
| 000001.SZ | 2024-02-19 | date_gap | WARNING | calendar gap is greater than 10 days | 11 |
