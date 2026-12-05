
-- Regional Purchase Ranking

with ranked_table as (select 
    region, 
    respondent_id, 
    purchase_amount, 
    ROW_NUMBER() over(PARTITION BY region order by purchase_amount desc) as row_num, 
    RANK() over(PARTITION BY region order by purchase_amount desc) as rnk, 
    DENSE_RANK() over(PARTITION BY region order by purchase_amount desc) as dense_rnk
from survey_data_messy
where region is not null and purchase_amount is not null)

select region, respondent_id, purchase_amount, row_num, rnk, dense_rnk from ranked_table
ORDER BY region asc, row_num asc;

-- Duplicate Audit Report
with dup_noted_table as (select 
    respondent_id, 
    region, 
    product, 
    purchase_amount, 
    response_date, 
    ROW_NUMBER() over(PARTITION BY respondent_id ORDER BY response_date desc,purchase_amount desc, satisfaction_score desc) dup_num
from survey_data_messy)
select respondent_id, 
    region, 
    product, 
    purchase_amount, 
    response_date, 
    dup_num
from dup_noted_table
where dup_num>1
ORDER BY respondent_id,dup_num;

-- Clean Deduplicated Dataset
with dup_noted_table as (select 
    respondent_id, 
    region, 
    product, 
    satisfaction_score, 
    purchase_amount, 
    response_date, 
    ROW_NUMBER() over(PARTITION BY respondent_id ORDER BY response_date desc,purchase_amount desc, satisfaction_score desc) dup_num
from survey_data_messy)
select respondent_id, 
    region, 
    product,
    satisfaction_score, 
    purchase_amount, 
    response_date
from dup_noted_table
where dup_num=1
ORDER BY respondent_id;

-- Sequential Purchase Audit
select 
    respondent_id, 
    response_date, 
    purchase_amount, 
    lag(purchase_amount) over(PARTITION BY region order by response_date,respondent_id) as prev_purchase_amount,
    lead(purchase_amount) over(PARTITION BY region order by response_date,respondent_id) as next_purchase_amount,
    purchase_amount-lag(purchase_amount) over(PARTITION BY region order by response_date,respondent_id) as amount_delta 
from survey_data_messy
where region='West' and purchase_amount is not null and response_date is not NULL
ORDER BY response_date,respondent_id;

--Cumulative Regional Spend Progression
select 
    region, 
    respondent_id, 
    response_date, 
    purchase_amount, 
    sum(purchase_amount) over(PARTITION BY region order by response_date,respondent_id) running_region_spend,
    SUM(purchase_amount) over(PARTITION BY region) region_total_spend
from survey_data_messy 
where region is not null and purchase_amount is not null and response_date is not null
ORDER BY region,response_date,respondent_id;

--Regional Source-vs-Target Drift Reconciliation

with ranked_cte as (select 
    respondent_id,
    COALESCE(region,'MISSING') as region_group,
    purchase_amount,
    response_date,
    ROW_NUMBER() over(PARTITION BY respondent_id ORDER BY response_date desc, purchase_amount desc, satisfaction_score desc) as rn
from survey_data_messy 
where purchase_amount is not null)

select 
    region_group,
    count(*) as source_rows,
    SUM(case when rn=1 then 1 else 0 end) as target_rows,
    count(*)-SUM(case when rn=1 then 1 else 0 end) as row_drift,
    SUM(purchase_amount) as source_spend,
    SUM(case when rn=1 then purchase_amount else 0 end) as target_spend,
    SUM(purchase_amount)-SUM(case when rn=1 then purchase_amount else 0 end) as spend_drift
from ranked_cte
group by region_group
ORDER BY region_group;
