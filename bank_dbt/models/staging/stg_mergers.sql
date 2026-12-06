select
    cast(ACQ_CERT as integer)   as acquirer_cert,
    cast(OUT_CERT as integer)   as absorbed_cert,
    OUT_INSTNAME                as absorbed_bank_name,
    cast(EFFDATE as date)       as effective_date
from {{ source('fdic', 'raw_mergers') }}