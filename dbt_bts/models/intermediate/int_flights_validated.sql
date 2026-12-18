select
    f.*,
    case
        when f.flight_date           is null                then 'invalid_flight_date'
        when f.airline_id            is null                then 'missing_airline_id'
        when f.origin_airport_id     is null
          or f.dest_airport_id       is null                then 'missing_airport_id'
        when f.is_cancelled          is null                then 'invalid_cancelled_flag'
        when f.is_cancelled
         and f.cancellation_code     is null                then 'cancelled_without_code'
        when f.distance_miles < 0                           then 'negative_distance'
    end as reject_reason
from {{ ref('stg_flights') }} as f
join {{ source('ops', 'load_history') }} as lh
    on lh.id = f._load_id
where lh.status = 'active'