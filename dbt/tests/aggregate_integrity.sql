select extract_year, zipcode
from {{ ref('agg_zip_dog_names') }}
group by extract_year, zipcode
having abs(sum(local_share) - 1) > 0.00000001
    or sum(local_count) != max(zip_total)
    or count(*) != count(distinct dog_name)
    or min(local_share) < 0 or max(local_share) > 1
