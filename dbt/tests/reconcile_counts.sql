with raw_count as (
    select count(*) as n from {{ source('dog_licenses', 'DOG_LICENSES') }}
), staging as (
    select count(*) as n, count_if(is_eligible) as eligible from {{ ref('stg_dog_licenses') }}
), aggregate_count as (
    select sum(local_count) as n from {{ ref('agg_zip_dog_names') }}
)
select * from raw_count r cross join staging s cross join aggregate_count a
where r.n != s.n or s.eligible != a.n or s.eligible = 0
