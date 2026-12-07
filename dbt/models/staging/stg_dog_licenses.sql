with typed as (
    select
        source_row_id,
        extract_year,
        payload:animalname::varchar as original_name,
        upper(regexp_replace(trim(payload:animalname::varchar), '\\s+', ' ')) as dog_name,
        regexp_replace(trim(payload:zipcode::varchar), '\\.0+$', '') as zipcode,
        payload:breedname::varchar as breed_name,
        payload:animalgender::varchar as animal_gender,
        try_to_date(payload:licenseissueddate::varchar) as license_issued_date,
        try_to_date(payload:licenseexpireddate::varchar) as license_expired_date,
        batch_id,
        retrieved_at
    from {{ source('dog_licenses', 'DOG_LICENSES') }}
), classified as (
    select t.*,
        case
            when coalesce(t.dog_name, '') in ('', 'UNKNOWN', 'NAME NOT PROVIDED', 'NOT PROVIDED', 'UNNAMED', 'NO NAME', 'NONE', 'N/A', 'NA', 'TBD')
                then 'missing_or_placeholder_name'
            when t.zipcode is null or not regexp_like(t.zipcode, '[0-9]{5}')
                then 'invalid_zip_format'
            when g.zipcode is null then 'outside_zcta_reference'
            else 'eligible'
        end as eligibility_reason
    from typed t
    left join {{ ref('nyc_zctas') }} g on t.zipcode = g.zipcode
)
select *, eligibility_reason = 'eligible' as is_eligible from classified
