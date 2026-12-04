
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