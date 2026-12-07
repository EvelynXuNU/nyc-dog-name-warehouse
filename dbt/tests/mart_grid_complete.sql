with expected as (
    select extract_year, count(distinct zipcode) * count(distinct dog_name) as n
    from {{ ref('agg_zip_dog_names') }} group by extract_year
), actual as (
    select extract_year, count(*) as n from {{ ref('mart_dog_name_comparison') }} group by extract_year
)
select e.* from expected e left join actual a using (extract_year)
where a.n is null or e.n != a.n
