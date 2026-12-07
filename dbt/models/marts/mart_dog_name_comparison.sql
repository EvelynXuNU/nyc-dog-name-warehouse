with local as (
    select * from {{ ref('agg_zip_dog_names') }}
), names as (
    select extract_year, dog_name, sum(local_count) as city_count
    from local group by extract_year, dog_name
), city as (
    select *, sum(city_count) over (partition by extract_year) as city_total
    from names
), zips as (
    select extract_year, zipcode, max(zip_total) as zip_total
    from local group by extract_year, zipcode
), comparisons as (
    select z.extract_year, z.zipcode, c.dog_name,
        coalesce(l.local_count, 0) as local_count,
        z.zip_total, c.city_count, c.city_total,
        coalesce(l.local_count, 0)::float / nullif(z.zip_total, 0) as local_share,
        c.city_count::float / nullif(c.city_total, 0) as city_share
    from zips z
    join city c on z.extract_year = c.extract_year
    left join local l on z.extract_year = l.extract_year
        and z.zipcode = l.zipcode and c.dog_name = l.dog_name
)
select *, 100.0 * (local_share - city_share) as difference_pp,
    row_number() over (
        partition by extract_year, zipcode order by local_count desc, dog_name asc
    ) as local_rank
from comparisons
