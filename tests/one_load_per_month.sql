select flight_month
from (
    select
        date_trunc('month', flight_date)::date as flight_month,
        count(distinct load_id)                as loads
    from {{ ref('int_flight_validated') }}
    group by flight_month
)
where loads > 1