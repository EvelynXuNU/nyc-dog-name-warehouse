select m.*
from {{ ref('mart_dog_name_comparison') }} m
left join {{ ref('agg_zip_dog_names') }} a
    on m.extract_year = a.extract_year and m.zipcode = a.zipcode and m.dog_name = a.dog_name
where m.local_count != coalesce(a.local_count, 0)
    or (m.local_count = 0 and abs(m.difference_pp + 100 * m.city_share) > 0.00000001)
