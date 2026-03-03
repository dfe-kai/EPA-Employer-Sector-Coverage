from db_connection import get_connection
import pandas as pd

def extract_ilr():
    conn = get_connection()
    query = """

        SELECT DD.Academic_Year AS `academic_year`     
        ,DD.collection_number AS `return_number`

        -- BREAKDOWNS
        ,AD.apprenticeship_code AS `Standard Code`
        ,AD.apprenticeship_title AS `Apprenticeship Name`
        ,AD.sector_subject_area_tier_1_description AS `SSAT1`
        ,EMP.apprenticeship_service_account_id AS `AccountID`
        ,EMP.apprenticeship_service_account_name AS `AccountName`
        ,EMP.apprenticeship_employer_type_description AS `Levy/Non-Levy`

        -- METRICS
        --,SUM(FLD.Achievements) AS `achievements`
        --,IFNULL(SUM(CASE WHEN OTC.Completion_Status_Code=3 AND LDP.Academic_Month_Number BETWEEN 1 AND DD.Collection_Number AND LDP.academic_year_id = DD.Academic_Year THEN 1 ELSE 0 END),0) AS `withdrawals`
        ,IFNULL(SUM(CASE WHEN SDP.Academic_Month_Number BETWEEN 1 AND DD.Collection_Number THEN FLD.Starts ELSE 0 END),0) AS `starts`

        -- TABLE JOINS
        FROM catalog_10_gold.further_education.fact_fe_learning_delivery AS FLD
        INNER JOIN catalog_10_gold.further_education.dim_programme AS PRG USING (programme_sk)
        INNER JOIN catalog_10_gold.further_education.dim_data_set AS DD USING (data_set_sk)
        INNER JOIN catalog_10_gold.further_education.dim_age AS AGE ON FLD.learner_age_start_of_aim_sk = AGE.age_sk
        INNER JOIN catalog_10_gold.further_education.dim_postcode_geography AS GEO ON FLD.learner_postcode_prior_to_enrolment_sk = GEO.postcode_geography_sk
        INNER JOIN catalog_10_gold.further_education.dim_apprenticeship_detail AS AD USING (apprenticeship_detail_sk)
        INNER JOIN catalog_10_gold.further_education.dim_date AS SDP ON FLD.start_date_sk = SDP.date_sk
        INNER JOIN catalog_10_gold.further_education.dim_date AS LDP ON FLD.actual_end_date_sk = LDP.date_sk
        INNER JOIN catalog_10_gold.further_education.dim_date AS AchD ON FLD.achievement_date_sk = AchD.date_sk
        INNER JOIN catalog_10_gold.further_education.dim_outcome AS OTC USING (outcome_sk) 
        INNER JOIN catalog_10_gold.further_education.dim_in_learning AS IL USING (in_learning_sk)
        INNER JOIN catalog_10_gold.further_education.dim_employer AS EMP USING (employer_sk)
        INNER JOIN catalog_10_gold.further_education.dim_provider AS PROV USING (provider_sk)
        INNER JOIN catalog_10_gold.further_education.dim_learner_attribute AS LE USING (learner_attribute_sk)
        INNER JOIN catalog_10_gold.further_education.dim_employment_status AS EmpStat USING (employment_status_sk)

        WHERE DD.data_set_sk IN (
        SELECT data_set_sk
        FROM catalog_10_gold.further_education.DIM_Data_Set
        WHERE academic_year IN (202425, 202324)
        AND  return_number IN (6, 14)
        )
        AND PRG.provision_type = 'Apprenticeship Programme'

        GROUP BY ALL

    """
    df = pd.read_sql(query, conn)
    return df

if __name__ == "__main__":
    df = extract_ilr()
    print(df.head())