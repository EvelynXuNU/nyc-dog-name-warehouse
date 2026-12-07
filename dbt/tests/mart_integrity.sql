select extract_year, zipcode
from {{ ref('mart_dog_name_comparison') }}
group by extract_year, zipcode
having count(*) != count(distinct dog_name)
    or sum(local_count) != max(zip_total)
    or abs(sum(local_share) - 1) > 0.00000001
    or abs(sum(city_share) - 1) > 0.00000001
    or sum(city_count) != max(city_total)
    or min(local_count) < 0
    or min(local_share) < 0 or max(local_share) > 1
    or max(abs(difference_pp - 100 * (local_share - city_share))) > 0.00000001
