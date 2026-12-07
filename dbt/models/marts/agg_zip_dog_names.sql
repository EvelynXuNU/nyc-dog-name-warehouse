with counts as (
    select extract_year, zipcode, dog_name, count(*) as local_count
    from {{ ref('stg_dog_licenses') }}
    where is_eligible
    group by extract_year, zipcode, dog_name
)
select *,
    sum(local_count) over (partition by extract_year, zipcode) as zip_total,
    local_count::float / nullif(zip_total, 0) as local_share
from counts
