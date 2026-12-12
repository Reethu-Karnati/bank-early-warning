select
    cast(CERT as integer)   as cert,
    NAME                    as bank_name,
    CITY                    as city,
    STALP                   as state
from {{ source('fdic', 'raw_institutions') }}