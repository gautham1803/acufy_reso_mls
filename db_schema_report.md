# Database Schema Report

Generated: 2026-05-08T02:31:01Z
Database: reso_mls@ldb.acufy.ai:5432

---

## PostgreSQL Version

 PostgreSQL 18.3 on x86_64-amazon-linux-gnu, compiled by gcc (GCC) 11.5.0 20240719 (Red Hat 11.5.0-5), 64-bit


---

## 1. Tables

| Table Name | Type |
|---|---|
|  association | BASE TABLE
|  caravan | BASE TABLE
|  caravan_stop | BASE TABLE
|  contact_listing_notes | BASE TABLE
|  contact_listings | BASE TABLE
|  contacts | BASE TABLE
|  entity_event | BASE TABLE
|  field | BASE TABLE
|  history_transactional | BASE TABLE
|  history_transactional_actris | BASE TABLE
|  history_transactional_mred | BASE TABLE
|  history_transactional_ntreis | BASE TABLE
|  internet_tracking | BASE TABLE
|  internet_tracking_summary | BASE TABLE
|  lock_or_box | BASE TABLE
|  lookup | BASE TABLE
|  media | BASE TABLE
|  media_actris | BASE TABLE
|  media_mred | BASE TABLE
|  media_ntreis | BASE TABLE
|  member | BASE TABLE
|  member_actris | BASE TABLE
|  member_association | BASE TABLE
|  member_mred | BASE TABLE
|  member_ntreis | BASE TABLE
|  member_state_license | BASE TABLE
|  mls | BASE TABLE
|  office | BASE TABLE
|  office_association | BASE TABLE
|  office_corporate_license | BASE TABLE
|  open_house | BASE TABLE
|  other_phone | BASE TABLE
|  ouid | BASE TABLE
|  property | BASE TABLE
|  property_actris | BASE TABLE
|  property_green_verification | BASE TABLE
|  property_mred | BASE TABLE
|  property_ntreis | BASE TABLE
|  property_power_production | BASE TABLE
|  property_power_storage | BASE TABLE
|  property_rooms | BASE TABLE
|  property_unit_types | BASE TABLE
|  prospecting | BASE TABLE
|  queue | BASE TABLE
|  reso_lookups | BASE TABLE
|  rules | BASE TABLE
|  saved_search | BASE TABLE
|  showing | BASE TABLE
|  showing_appointment | BASE TABLE
|  showing_availability | BASE TABLE
|  showing_request | BASE TABLE
|  social_media | BASE TABLE
|  team_members | BASE TABLE
|  teams | BASE TABLE
|  transaction_management | BASE TABLE
| 

---

## 2. Columns

| Table | Column | Type | Max Len | Nullable | Default | UDT |
|---|---|---|---|---|---|---|
|  association | id | bigint |  | NO | nextval('association_id_seq'::regclass) | int8
|  association | mls_id | integer |  | NO |  | int4
|  association | association_address1 | character varying | 50 | YES |  | varchar
|  association | association_address2 | character varying | 50 | YES |  | varchar
|  association | association_care_of | character varying | 30 | YES |  | varchar
|  association | association_charter_date | date |  | YES |  | date
|  association | association_city | character varying | 50 | YES |  | varchar
|  association | association_country | character varying | 2 | YES |  | varchar
|  association | association_county_or_parish | character varying | 50 | YES |  | varchar
|  association | association_fax | character varying | 16 | YES |  | varchar
|  association | association_key | character varying | 255 | YES |  | varchar
|  association | association_mail_address1 | character varying | 50 | YES |  | varchar
|  association | association_mail_address2 | character varying | 50 | YES |  | varchar
|  association | association_mail_care_of | character varying | 30 | YES |  | varchar
|  association | association_mail_city | character varying | 50 | YES |  | varchar
|  association | association_mail_country | character varying | 2 | YES |  | varchar
|  association | association_mail_county_or_parish | character varying | 50 | YES |  | varchar
|  association | association_mail_postal_code | character varying | 10 | YES |  | varchar
|  association | association_mail_postal_code_plus4 | character varying | 4 | YES |  | varchar
|  association | association_mail_state_of_province | character varying | 2 | YES |  | varchar
|  association | association_member | bigint |  | YES |  | int8
|  association | association_mls_id | character varying | 25 | YES |  | varchar
|  association | association_name | character varying | 255 | YES |  | varchar
|  association | association_national_association_id | character varying | 25 | YES |  | varchar
|  association | association_phone | character varying | 16 | YES |  | varchar
|  association | association_postal_code | character varying | 10 | YES |  | varchar
|  association | association_postal_code_plus4 | character varying | 4 | YES |  | varchar
|  association | association_social_media | jsonb |  | YES |  | jsonb
|  association | association_state_or_province | character varying | 2 | YES |  | varchar
|  association | association_status | character varying | 25 | YES |  | varchar
|  association | association_type | character varying | 50 | YES |  | varchar
|  association | executive_officer_member_key | character varying | 255 | YES |  | varchar
|  association | executive_officer_member_mls_id | character varying | 25 | YES |  | varchar
|  association | history_transactional | jsonb |  | YES |  | jsonb
|  association | modification_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  association | multiple_listing_service_id | character varying | 25 | YES |  | varchar
|  association | original_entry_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  association | originating_system | bigint |  | YES |  | int8
|  association | originating_system_association_key | character varying | 255 | YES |  | varchar
|  association | originating_system_id | character varying | 25 | YES |  | varchar
|  association | originating_system_name | character varying | 255 | YES |  | varchar
|  association | social_media_type | character varying | 25 | YES |  | varchar
|  association | social_media_url_or_id | character varying | 8000 | YES |  | varchar
|  association | source_system | bigint |  | YES |  | int8
|  association | source_system_association_key | character varying | 255 | YES |  | varchar
|  association | source_system_id | character varying | 25 | YES |  | varchar
|  association | source_system_name | character varying | 255 | YES |  | varchar
|  association | created_at | timestamp with time zone |  | YES | now() | timestamptz
|  association | updated_at | timestamp with time zone |  | YES | now() | timestamptz
|  caravan | id | bigint |  | NO | nextval('caravan_id_seq'::regclass) | int8
|  caravan | mls_id | integer |  | NO |  | int4
|  caravan | cancellation_policy_url | character varying | 8000 | YES |  | varchar
|  caravan | caravan_allowed_class_names | ARRAY |  | YES |  | _text
|  caravan | caravan_allowed_statuses | ARRAY |  | YES |  | _text
|  caravan | caravan_area_description | character varying | 1024 | YES |  | varchar
|  caravan | caravan_blackout_dates | character varying | 1024 | YES |  | varchar
|  caravan | caravan_date | date |  | YES |  | date
|  caravan | caravan_days_recurring | character varying | 50 | YES |  | varchar
|  caravan | caravan_end_time | timestamp with time zone |  | YES |  | timestamptz
|  caravan | caravan_input_deadline_description | character varying | 50 | YES |  | varchar
|  caravan | caravan_input_deadline_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  caravan | caravan_key | character varying | 255 | YES |  | varchar
|  caravan | caravan_name | character varying | 50 | YES |  | varchar
|  caravan | caravan_organizer_contact_info | character varying | 255 | YES |  | varchar
|  caravan | caravan_organizer_key | character varying | 255 | YES |  | varchar
|  caravan | caravan_organizer_mls_id | character varying | 25 | YES |  | varchar
|  caravan | caravan_organizer_name | character varying | 255 | YES |  | varchar
|  caravan | caravan_organizer_resource_name | character varying | 255 | YES |  | varchar
|  caravan | caravan_policy_url | character varying | 8000 | YES |  | varchar
|  caravan | caravan_remarks | character varying | 500 | YES |  | varchar
|  caravan | caravan_start_location | character varying | 50 | YES |  | varchar
|  caravan | caravan_start_location_giveaways | character varying | 255 | YES |  | varchar
|  caravan | caravan_start_location_refreshments | character varying | 255 | YES |  | varchar
|  caravan | caravan_start_time | timestamp with time zone |  | YES |  | timestamptz
|  caravan | caravan_status | character varying | 25 | YES |  | varchar
|  caravan | caravan_type | character varying | 25 | YES |  | varchar
|  caravan | modification_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  caravan | original_entry_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  caravan | originating_system_id | character varying | 25 | YES |  | varchar
|  caravan | originating_system_key | character varying | 255 | YES |  | varchar
|  caravan | originating_system_name | character varying | 255 | YES |  | varchar
|  caravan | source_system_id | character varying | 25 | YES |  | varchar
|  caravan | source_system_key | character varying | 255 | YES |  | varchar
|  caravan | source_system_name | character varying | 255 | YES |  | varchar
|  caravan | created_at | timestamp with time zone |  | YES | now() | timestamptz
|  caravan | updated_at | timestamp with time zone |  | YES | now() | timestamptz
|  caravan_stop | id | bigint |  | NO | nextval('caravan_stop_id_seq'::regclass) | int8
|  caravan_stop | mls_id | integer |  | NO |  | int4
|  caravan_stop | caravan_key | character varying | 255 | YES |  | varchar
|  caravan_stop | caravan_stop_key | character varying | 255 | YES |  | varchar
|  caravan_stop | modification_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  caravan_stop | original_entry_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  caravan_stop | originating_system_id | character varying | 25 | YES |  | varchar
|  caravan_stop | originating_system_key | character varying | 255 | YES |  | varchar
|  caravan_stop | originating_system_name | character varying | 255 | YES |  | varchar
|  caravan_stop | source_system_id | character varying | 25 | YES |  | varchar
|  caravan_stop | source_system_key | character varying | 255 | YES |  | varchar
|  caravan_stop | source_system_name | character varying | 255 | YES |  | varchar
|  caravan_stop | stop_attended_by | character varying | 25 | YES |  | varchar
|  caravan_stop | stop_class_name | character varying | 50 | YES |  | varchar
|  caravan_stop | stop_date | date |  | YES |  | date
|  caravan_stop | stop_end_time | timestamp with time zone |  | YES |  | timestamptz
|  caravan_stop | stop_id | character varying | 255 | YES |  | varchar
|  caravan_stop | stop_key | character varying | 255 | YES |  | varchar
|  caravan_stop | stop_order | numeric |  | YES |  | numeric
|  caravan_stop | stop_refreshments | character varying | 255 | YES |  | varchar
|  caravan_stop | stop_remarks | character varying | 500 | YES |  | varchar
|  caravan_stop | stop_resource_name | character varying | 50 | YES |  | varchar
|  caravan_stop | stop_showing_agent_first_name | character varying | 50 | YES |  | varchar
|  caravan_stop | stop_showing_agent_key | character varying | 255 | YES |  | varchar
|  caravan_stop | stop_showing_agent_last_name | character varying | 50 | YES |  | varchar
|  caravan_stop | stop_showing_agent_mls_id | character varying | 25 | YES |  | varchar
|  caravan_stop | stop_start_time | timestamp with time zone |  | YES |  | timestamptz
|  caravan_stop | created_at | timestamp with time zone |  | YES | now() | timestamptz
|  caravan_stop | updated_at | timestamp with time zone |  | YES | now() | timestamptz
|  contact_listing_notes | id | bigint |  | NO | nextval('contact_listing_notes_id_seq'::regclass) | int8
|  contact_listing_notes | mls_id | integer |  | NO |  | int4
|  contact_listing_notes | contact | bigint |  | YES |  | int8
|  contact_listing_notes | contact_key | character varying | 255 | YES |  | varchar
|  contact_listing_notes | contact_listing_notes_key | character varying | 255 | YES |  | varchar
|  contact_listing_notes | history_transactional | jsonb |  | YES |  | jsonb
|  contact_listing_notes | listing | bigint |  | YES |  | int8
|  contact_listing_notes | listing_id | character varying | 255 | YES |  | varchar
|  contact_listing_notes | listing_key | character varying | 255 | YES |  | varchar
|  contact_listing_notes | modification_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  contact_listing_notes | note_contents | character varying | 500 | YES |  | varchar
|  contact_listing_notes | noted_by | character varying | 25 | YES |  | varchar
|  contact_listing_notes | created_at | timestamp with time zone |  | YES | now() | timestamptz
|  contact_listing_notes | updated_at | timestamp with time zone |  | YES | now() | timestamptz
|  contact_listings | id | bigint |  | NO | nextval('contact_listings_id_seq'::regclass) | int8
|  contact_listings | mls_id | integer |  | NO |  | int4
|  contact_listings | agent_notes_unread_yn | boolean |  | YES |  | bool
|  contact_listings | class_name | character varying | 50 | YES |  | varchar
|  contact_listings | contact | bigint |  | YES |  | int8
|  contact_listings | contact_key | character varying | 255 | YES |  | varchar
|  contact_listings | contact_listing_preference | character varying | 25 | YES |  | varchar
|  contact_listings | contact_listings_key | character varying | 255 | YES |  | varchar
|  contact_listings | contact_login_id | character varying | 25 | YES |  | varchar
|  contact_listings | contact_notes_unread_yn | boolean |  | YES |  | bool
|  contact_listings | direct_email_yn | boolean |  | YES |  | bool
|  contact_listings | history_transactional | jsonb |  | YES |  | jsonb
|  contact_listings | last_agent_note_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  contact_listings | last_contact_note_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  contact_listings | listing | bigint |  | YES |  | int8
|  contact_listings | listing_id | character varying | 255 | YES |  | varchar
|  contact_listings | listing_key | character varying | 255 | YES |  | varchar
|  contact_listings | listing_modification_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  contact_listings | listing_notes | jsonb |  | YES |  | jsonb
|  contact_listings | listing_sent_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  contact_listings | listing_viewed_yn | boolean |  | YES |  | bool
|  contact_listings | modification_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  contact_listings | portal_last_visited_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  contact_listings | resource_name | character varying | 50 | YES |  | varchar
|  contact_listings | created_at | timestamp with time zone |  | YES | now() | timestamptz
|  contact_listings | updated_at | timestamp with time zone |  | YES | now() | timestamptz
|  contacts | id | bigint |  | NO | nextval('contacts_id_seq'::regclass) | int8
|  contacts | mls_id | integer |  | NO |  | int4
|  contacts | anniversary | date |  | YES |  | date
|  contacts | assistant_email | character varying | 80 | YES |  | varchar
|  contacts | assistant_name | character varying | 150 | YES |  | varchar
|  contacts | assistant_phone | character varying | 16 | YES |  | varchar
|  contacts | assistant_phone_ext | character varying | 10 | YES |  | varchar
|  contacts | birthdate | date |  | YES |  | date
|  contacts | business_fax | character varying | 16 | YES |  | varchar
|  contacts | children | character varying | 150 | YES |  | varchar
|  contacts | company | character varying | 50 | YES |  | varchar
|  contacts | contact_key | character varying | 255 | YES |  | varchar
|  contacts | contact_login_id | character varying | 25 | YES |  | varchar
|  contacts | contact_password | character varying | 25 | YES |  | varchar
|  contacts | contacts_other_phone | jsonb |  | YES |  | jsonb
|  contacts | contacts_social_media | jsonb |  | YES |  | jsonb
|  contacts | contact_status | character varying | 25 | YES |  | varchar
|  contacts | contact_type | ARRAY |  | YES |  | _text
|  contacts | department | character varying | 50 | YES |  | varchar
|  contacts | direct_phone | character varying | 16 | YES |  | varchar
|  contacts | email | character varying | 80 | YES |  | varchar
|  contacts | email2 | character varying | 80 | YES |  | varchar
|  contacts | email3 | character varying | 80 | YES |  | varchar
|  contacts | first_name | character varying | 50 | YES |  | varchar
|  contacts | full_name | character varying | 150 | YES |  | varchar
|  contacts | home_address1 | character varying | 50 | YES |  | varchar
|  contacts | home_address2 | character varying | 50 | YES |  | varchar
|  contacts | home_carrier_route | character varying | 9 | YES |  | varchar
|  contacts | home_city | character varying | 50 | YES |  | varchar
|  contacts | home_country | character varying | 2 | YES |  | varchar
|  contacts | home_county_or_parish | character varying | 50 | YES |  | varchar
|  contacts | home_fax | character varying | 16 | YES |  | varchar
|  contacts | home_phone | character varying | 16 | YES |  | varchar
|  contacts | home_postal_code | character varying | 10 | YES |  | varchar
|  contacts | home_postal_code_plus4 | character varying | 4 | YES |  | varchar
|  contacts | home_state_or_province | character varying | 2 | YES |  | varchar
|  contacts | job_title | character varying | 50 | YES |  | varchar
|  contacts | language | ARRAY |  | YES |  | _text
|  contacts | last_name | character varying | 50 | YES |  | varchar
|  contacts | lead_source | character varying | 150 | YES |  | varchar
|  contacts | middle_name | character varying | 50 | YES |  | varchar
|  contacts | mobile_phone | character varying | 16 | YES |  | varchar
|  contacts | modification_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  contacts | name_prefix | character varying | 10 | YES |  | varchar
|  contacts | name_suffix | character varying | 10 | YES |  | varchar
|  contacts | nickname | character varying | 50 | YES |  | varchar
|  contacts | notes | character varying | 1024 | YES |  | varchar
|  contacts | office_phone | character varying | 16 | YES |  | varchar
|  contacts | office_phone_ext | character varying | 10 | YES |  | varchar
|  contacts | original_entry_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  contacts | originating_system_contact_key | character varying | 255 | YES |  | varchar
|  contacts | originating_system_id | character varying | 25 | YES |  | varchar
|  contacts | originating_system_name | character varying | 255 | YES |  | varchar
|  contacts | other_address1 | character varying | 50 | YES |  | varchar
|  contacts | other_address2 | character varying | 50 | YES |  | varchar
|  contacts | other_carrier_route | character varying | 9 | YES |  | varchar
|  contacts | other_city | character varying | 50 | YES |  | varchar
|  contacts | other_country | character varying | 2 | YES |  | varchar
|  contacts | other_county_or_parish | character varying | 50 | YES |  | varchar
|  contacts | other_phone_type | character varying | 25 | YES |  | varchar
|  contacts | other_postal_code | character varying | 10 | YES |  | varchar
|  contacts | other_postal_code_plus4 | character varying | 4 | YES |  | varchar
|  contacts | other_state_or_province | character varying | 2 | YES |  | varchar
|  contacts | owner_member_id | character varying | 25 | YES |  | varchar
|  contacts | owner_member_key | character varying | 255 | YES |  | varchar
|  contacts | pager | character varying | 16 | YES |  | varchar
|  contacts | phone_ttytdd | character varying | 16 | YES |  | varchar
|  contacts | preferred_address | character varying | 255 | YES |  | varchar
|  contacts | preferred_phone | character varying | 255 | YES |  | varchar
|  contacts | referred_by | character varying | 150 | YES |  | varchar
|  contacts | reverse_prospecting_enabled_yn | boolean |  | YES |  | bool
|  contacts | social_media_type | character varying | 25 | YES |  | varchar
|  contacts | source_system_contact_key | character varying | 255 | YES |  | varchar
|  contacts | source_system_id | character varying | 25 | YES |  | varchar
|  contacts | source_system_name | character varying | 255 | YES |  | varchar
|  contacts | spouse_partner_name | character varying | 150 | YES |  | varchar
|  contacts | toll_free_phone | character varying | 16 | YES |  | varchar
|  contacts | voice_mail | character varying | 16 | YES |  | varchar
|  contacts | voice_mail_ext | character varying | 10 | YES |  | varchar
|  contacts | work_address1 | character varying | 50 | YES |  | varchar
|  contacts | work_address2 | character varying | 50 | YES |  | varchar
|  contacts | work_carrier_route | character varying | 9 | YES |  | varchar
|  contacts | work_city | character varying | 50 | YES |  | varchar
|  contacts | work_country | character varying | 2 | YES |  | varchar
|  contacts | work_county_or_parish | character varying | 50 | YES |  | varchar
|  contacts | work_postal_code | character varying | 10 | YES |  | varchar
|  contacts | work_postal_code_plus4 | character varying | 4 | YES |  | varchar
|  contacts | work_state_or_province | character varying | 2 | YES |  | varchar
|  contacts | created_at | timestamp with time zone |  | YES | now() | timestamptz
|  contacts | updated_at | timestamp with time zone |  | YES | now() | timestamptz
|  entity_event | id | bigint |  | NO | nextval('entity_event_id_seq'::regclass) | int8
|  entity_event | mls_id | integer |  | NO |  | int4
|  entity_event | entity_event_sequence | numeric |  | YES |  | numeric
|  entity_event | resource_name | character varying | 255 | YES |  | varchar
|  entity_event | resource_record_key | character varying | 255 | YES |  | varchar
|  entity_event | resource_record_url | character varying | 8000 | YES |  | varchar
|  entity_event | created_at | timestamp with time zone |  | YES | now() | timestamptz
|  entity_event | updated_at | timestamp with time zone |  | YES | now() | timestamptz
|  field | id | bigint |  | NO | nextval('field_id_seq'::regclass) | int8
|  field | mls_id | integer |  | NO |  | int4
|  field | field_key | text |  | YES |  | text
|  field | field_name | text |  | YES |  | text
|  field | modification_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  field | resource_name | text |  | YES |  | text
|  field | created_at | timestamp with time zone |  | YES | now() | timestamptz
|  field | updated_at | timestamp with time zone |  | YES | now() | timestamptz
|  history_transactional | id | bigint |  | NO | nextval('history_transactional_id_seq'::regclass) | int8
|  history_transactional | mls_id | integer |  | NO |  | int4
|  history_transactional | changed_by_member | bigint |  | YES |  | int8
|  history_transactional | changed_by_member_id | character varying | 25 | YES |  | varchar
|  history_transactional | changed_by_member_key | character varying | 255 | YES |  | varchar
|  history_transactional | change_type | character varying | 255 | YES |  | varchar
|  history_transactional | class_name | character varying | 255 | YES |  | varchar
|  history_transactional | entity_event_sequence | numeric |  | YES |  | numeric
|  history_transactional | field_key | character varying | 255 | YES |  | varchar
|  history_transactional | field_name | character varying | 255 | YES |  | varchar
|  history_transactional | history_transactional_key | character varying | 255 | YES |  | varchar
|  history_transactional | modification_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  history_transactional | new_value | character varying | 8000 | YES |  | varchar
|  history_transactional | originating_system | bigint |  | YES |  | int8
|  history_transactional | originating_system_history_key | character varying | 255 | YES |  | varchar
|  history_transactional | originating_system_id | character varying | 25 | YES |  | varchar
|  history_transactional | originating_system_name | character varying | 255 | YES |  | varchar
|  history_transactional | previous_value | character varying | 8000 | YES |  | varchar
|  history_transactional | resource_name | character varying | 255 | YES |  | varchar
|  history_transactional | resource_record_id | character varying | 255 | YES |  | varchar
|  history_transactional | resource_record_key | character varying | 255 | YES |  | varchar
|  history_transactional | source_system | bigint |  | YES |  | int8
|  history_transactional | source_system_history_key | character varying | 255 | YES |  | varchar
|  history_transactional | source_system_id | character varying | 25 | YES |  | varchar
|  history_transactional | source_system_name | character varying | 255 | YES |  | varchar
|  history_transactional | created_at | timestamp with time zone |  | YES | now() | timestamptz
|  history_transactional | updated_at | timestamp with time zone |  | YES | now() | timestamptz
|  history_transactional_actris | id | bigint |  | NO | nextval('history_transactional_id_seq'::regclass) | int8
|  history_transactional_actris | mls_id | integer |  | NO |  | int4
|  history_transactional_actris | changed_by_member | bigint |  | YES |  | int8
|  history_transactional_actris | changed_by_member_id | character varying | 25 | YES |  | varchar
|  history_transactional_actris | changed_by_member_key | character varying | 255 | YES |  | varchar
|  history_transactional_actris | change_type | character varying | 255 | YES |  | varchar
|  history_transactional_actris | class_name | character varying | 255 | YES |  | varchar
|  history_transactional_actris | entity_event_sequence | numeric |  | YES |  | numeric
|  history_transactional_actris | field_key | character varying | 255 | YES |  | varchar
|  history_transactional_actris | field_name | character varying | 255 | YES |  | varchar
|  history_transactional_actris | history_transactional_key | character varying | 255 | YES |  | varchar
|  history_transactional_actris | modification_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  history_transactional_actris | new_value | character varying | 8000 | YES |  | varchar
|  history_transactional_actris | originating_system | bigint |  | YES |  | int8
|  history_transactional_actris | originating_system_history_key | character varying | 255 | YES |  | varchar
|  history_transactional_actris | originating_system_id | character varying | 25 | YES |  | varchar
|  history_transactional_actris | originating_system_name | character varying | 255 | YES |  | varchar
|  history_transactional_actris | previous_value | character varying | 8000 | YES |  | varchar
|  history_transactional_actris | resource_name | character varying | 255 | YES |  | varchar
|  history_transactional_actris | resource_record_id | character varying | 255 | YES |  | varchar
|  history_transactional_actris | resource_record_key | character varying | 255 | YES |  | varchar
|  history_transactional_actris | source_system | bigint |  | YES |  | int8
|  history_transactional_actris | source_system_history_key | character varying | 255 | YES |  | varchar
|  history_transactional_actris | source_system_id | character varying | 25 | YES |  | varchar
|  history_transactional_actris | source_system_name | character varying | 255 | YES |  | varchar
|  history_transactional_actris | created_at | timestamp with time zone |  | YES | now() | timestamptz
|  history_transactional_actris | updated_at | timestamp with time zone |  | YES | now() | timestamptz
|  history_transactional_mred | id | bigint |  | NO | nextval('history_transactional_id_seq'::regclass) | int8
|  history_transactional_mred | mls_id | integer |  | NO |  | int4
|  history_transactional_mred | changed_by_member | bigint |  | YES |  | int8
|  history_transactional_mred | changed_by_member_id | character varying | 25 | YES |  | varchar
|  history_transactional_mred | changed_by_member_key | character varying | 255 | YES |  | varchar
|  history_transactional_mred | change_type | character varying | 255 | YES |  | varchar
|  history_transactional_mred | class_name | character varying | 255 | YES |  | varchar
|  history_transactional_mred | entity_event_sequence | numeric |  | YES |  | numeric
|  history_transactional_mred | field_key | character varying | 255 | YES |  | varchar
|  history_transactional_mred | field_name | character varying | 255 | YES |  | varchar
|  history_transactional_mred | history_transactional_key | character varying | 255 | YES |  | varchar
|  history_transactional_mred | modification_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  history_transactional_mred | new_value | character varying | 8000 | YES |  | varchar
|  history_transactional_mred | originating_system | bigint |  | YES |  | int8
|  history_transactional_mred | originating_system_history_key | character varying | 255 | YES |  | varchar
|  history_transactional_mred | originating_system_id | character varying | 25 | YES |  | varchar
|  history_transactional_mred | originating_system_name | character varying | 255 | YES |  | varchar
|  history_transactional_mred | previous_value | character varying | 8000 | YES |  | varchar
|  history_transactional_mred | resource_name | character varying | 255 | YES |  | varchar
|  history_transactional_mred | resource_record_id | character varying | 255 | YES |  | varchar
|  history_transactional_mred | resource_record_key | character varying | 255 | YES |  | varchar
|  history_transactional_mred | source_system | bigint |  | YES |  | int8
|  history_transactional_mred | source_system_history_key | character varying | 255 | YES |  | varchar
|  history_transactional_mred | source_system_id | character varying | 25 | YES |  | varchar
|  history_transactional_mred | source_system_name | character varying | 255 | YES |  | varchar
|  history_transactional_mred | created_at | timestamp with time zone |  | YES | now() | timestamptz
|  history_transactional_mred | updated_at | timestamp with time zone |  | YES | now() | timestamptz
|  history_transactional_ntreis | id | bigint |  | NO | nextval('history_transactional_id_seq'::regclass) | int8
|  history_transactional_ntreis | mls_id | integer |  | NO |  | int4
|  history_transactional_ntreis | changed_by_member | bigint |  | YES |  | int8
|  history_transactional_ntreis | changed_by_member_id | character varying | 25 | YES |  | varchar
|  history_transactional_ntreis | changed_by_member_key | character varying | 255 | YES |  | varchar
|  history_transactional_ntreis | change_type | character varying | 255 | YES |  | varchar
|  history_transactional_ntreis | class_name | character varying | 255 | YES |  | varchar
|  history_transactional_ntreis | entity_event_sequence | numeric |  | YES |  | numeric
|  history_transactional_ntreis | field_key | character varying | 255 | YES |  | varchar
|  history_transactional_ntreis | field_name | character varying | 255 | YES |  | varchar
|  history_transactional_ntreis | history_transactional_key | character varying | 255 | YES |  | varchar
|  history_transactional_ntreis | modification_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  history_transactional_ntreis | new_value | character varying | 8000 | YES |  | varchar
|  history_transactional_ntreis | originating_system | bigint |  | YES |  | int8
|  history_transactional_ntreis | originating_system_history_key | character varying | 255 | YES |  | varchar
|  history_transactional_ntreis | originating_system_id | character varying | 25 | YES |  | varchar
|  history_transactional_ntreis | originating_system_name | character varying | 255 | YES |  | varchar
|  history_transactional_ntreis | previous_value | character varying | 8000 | YES |  | varchar
|  history_transactional_ntreis | resource_name | character varying | 255 | YES |  | varchar
|  history_transactional_ntreis | resource_record_id | character varying | 255 | YES |  | varchar
|  history_transactional_ntreis | resource_record_key | character varying | 255 | YES |  | varchar
|  history_transactional_ntreis | source_system | bigint |  | YES |  | int8
|  history_transactional_ntreis | source_system_history_key | character varying | 255 | YES |  | varchar
|  history_transactional_ntreis | source_system_id | character varying | 25 | YES |  | varchar
|  history_transactional_ntreis | source_system_name | character varying | 255 | YES |  | varchar
|  history_transactional_ntreis | created_at | timestamp with time zone |  | YES | now() | timestamptz
|  history_transactional_ntreis | updated_at | timestamp with time zone |  | YES | now() | timestamptz
|  internet_tracking | id | bigint |  | NO | nextval('internet_tracking_id_seq'::regclass) | int8
|  internet_tracking | mls_id | integer |  | NO |  | int4
|  internet_tracking | actor_city | character varying | 50 | YES |  | varchar
|  internet_tracking | actor_email | character varying | 80 | YES |  | varchar
|  internet_tracking | actor_id | character varying | 25 | YES |  | varchar
|  internet_tracking | actor_ip | character varying | 39 | YES |  | varchar
|  internet_tracking | actor_key | character varying | 255 | YES |  | varchar
|  internet_tracking | actor_latitude | numeric |  | YES |  | numeric
|  internet_tracking | actor_longitude | numeric |  | YES |  | numeric
|  internet_tracking | actor_originating_system | bigint |  | YES |  | int8
|  internet_tracking | actor_originating_system_id | character varying | 25 | YES |  | varchar
|  internet_tracking | actor_originating_system_name | character varying | 255 | YES |  | varchar
|  internet_tracking | actor_phone | character varying | 16 | YES |  | varchar
|  internet_tracking | actor_phone_ext | character varying | 10 | YES |  | varchar
|  internet_tracking | actor_postal_code | character varying | 10 | YES |  | varchar
|  internet_tracking | actor_postal_code_plus4 | character varying | 4 | YES |  | varchar
|  internet_tracking | actor_region | character varying | 150 | YES |  | varchar
|  internet_tracking | actor_source_system | bigint |  | YES |  | int8
|  internet_tracking | actor_source_system_id | character varying | 25 | YES |  | varchar
|  internet_tracking | actor_source_system_name | character varying | 255 | YES |  | varchar
|  internet_tracking | actor_state_or_province | character varying | 2 | YES |  | varchar
|  internet_tracking | actor_type | character varying | 25 | YES |  | varchar
|  internet_tracking | color_depth | numeric |  | YES |  | numeric
|  internet_tracking | device_type | character varying | 128 | YES |  | varchar
|  internet_tracking | event_description | character varying | 1024 | YES |  | varchar
|  internet_tracking | event_key | character varying | 255 | YES |  | varchar
|  internet_tracking | event_label | character varying | 50 | YES |  | varchar
|  internet_tracking | event_originating_system | bigint |  | YES |  | int8
|  internet_tracking | event_originating_system_id | character varying | 25 | YES |  | varchar
|  internet_tracking | event_originating_system_name | character varying | 255 | YES |  | varchar
|  internet_tracking | event_reported_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  internet_tracking | event_source | character varying | 128 | YES |  | varchar
|  internet_tracking | event_source_system | bigint |  | YES |  | int8
|  internet_tracking | event_source_system_id | character varying | 25 | YES |  | varchar
|  internet_tracking | event_source_system_name | character varying | 255 | YES |  | varchar
|  internet_tracking | event_target | character varying | 25 | YES |  | varchar
|  internet_tracking | event_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  internet_tracking | event_type | character varying | 128 | YES |  | varchar
|  internet_tracking | object_id | character varying | 255 | YES |  | varchar
|  internet_tracking | object_id_type | character varying | 128 | YES |  | varchar
|  internet_tracking | object_key | character varying | 255 | YES |  | varchar
|  internet_tracking | object_originating_system | bigint |  | YES |  | int8
|  internet_tracking | object_originating_system_id | character varying | 25 | YES |  | varchar
|  internet_tracking | object_originating_system_name | character varying | 255 | YES |  | varchar
|  internet_tracking | object_source_system | bigint |  | YES |  | int8
|  internet_tracking | object_source_system_id | character varying | 25 | YES |  | varchar
|  internet_tracking | object_source_system_name | character varying | 255 | YES |  | varchar
|  internet_tracking | object_type | character varying | 128 | YES |  | varchar
|  internet_tracking | object_url | character varying | 8000 | YES |  | varchar
|  internet_tracking | originating_system_actor_key | character varying | 255 | YES |  | varchar
|  internet_tracking | originating_system_event_key | character varying | 255 | YES |  | varchar
|  internet_tracking | originating_system_object_key | character varying | 255 | YES |  | varchar
|  internet_tracking | referring_url | character varying | 8000 | YES |  | varchar
|  internet_tracking | screen_height | numeric |  | YES |  | numeric
|  internet_tracking | screen_width | numeric |  | YES |  | numeric
|  internet_tracking | session_id | character varying | 255 | YES |  | varchar
|  internet_tracking | source_system_actor_key | character varying | 255 | YES |  | varchar
|  internet_tracking | source_system_event_key | character varying | 255 | YES |  | varchar
|  internet_tracking | source_system_object_key | character varying | 255 | YES |  | varchar
|  internet_tracking | time_zone_offset | numeric |  | YES |  | numeric
|  internet_tracking | user_agent | character varying | 255 | YES |  | varchar
|  internet_tracking | created_at | timestamp with time zone |  | YES | now() | timestamptz
|  internet_tracking | updated_at | timestamp with time zone |  | YES | now() | timestamptz
|  internet_tracking_summary | id | bigint |  | NO | nextval('internet_tracking_summary_id_seq'::regclass) | int8
|  internet_tracking_summary | mls_id | integer |  | NO |  | int4
|  internet_tracking_summary | end_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  internet_tracking_summary | internet_tracking_summary_key | character varying | 255 | YES |  | varchar
|  internet_tracking_summary | listing_id | character varying | 255 | YES |  | varchar
|  internet_tracking_summary | mobile_logins | numeric |  | YES |  | numeric
|  internet_tracking_summary | modification_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  internet_tracking_summary | originating_system_name | character varying | 255 | YES |  | varchar
|  internet_tracking_summary | response_type | character varying | 128 | YES |  | varchar
|  internet_tracking_summary | start_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  internet_tracking_summary | cma_created_count | numeric |  | YES |  | numeric
|  internet_tracking_summary | cma_emailed_count | numeric |  | YES |  | numeric
|  internet_tracking_summary | cma_ran_count | numeric |  | YES |  | numeric
|  internet_tracking_summary | cma_shared_count | numeric |  | YES |  | numeric
|  internet_tracking_summary | inquiry_count | numeric |  | YES |  | numeric
|  internet_tracking_summary | impression_count | numeric |  | YES |  | numeric
|  internet_tracking_summary | mobile_app_impression_count | numeric |  | YES |  | numeric
|  internet_tracking_summary | listings_emailed_count | numeric |  | YES |  | numeric
|  internet_tracking_summary | favorited_count | numeric |  | YES |  | numeric
|  internet_tracking_summary | shared_count | numeric |  | YES |  | numeric
|  internet_tracking_summary | view_count | numeric |  | YES |  | numeric
|  internet_tracking_summary | mobile_app_view_count | numeric |  | YES |  | numeric
|  internet_tracking_summary | total_logins | numeric |  | YES |  | numeric
|  internet_tracking_summary | showing_completed_count | numeric |  | YES |  | numeric
|  internet_tracking_summary | showing_requested_count | numeric |  | YES |  | numeric
|  internet_tracking_summary | tracking_date | date |  | YES |  | date
|  internet_tracking_summary | tracking_type | character varying | 128 | YES |  | varchar
|  internet_tracking_summary | tracking_values | character varying | 255 | YES |  | varchar
|  internet_tracking_summary | unique_logins | numeric |  | YES |  | numeric
|  internet_tracking_summary | created_at | timestamp with time zone |  | YES | now() | timestamptz
|  internet_tracking_summary | updated_at | timestamp with time zone |  | YES | now() | timestamptz
|  lock_or_box | id | bigint |  | NO | nextval('lock_or_box_id_seq'::regclass) | int8
|  lock_or_box | mls_id | integer |  | NO |  | int4
|  lock_or_box | history_transactional | jsonb |  | YES |  | jsonb
|  lock_or_box | key_or_credential_id | character varying | 25 | YES |  | varchar
|  lock_or_box | list_agent_full_name | character varying | 150 | YES |  | varchar
|  lock_or_box | listing_address1 | character varying | 50 | YES |  | varchar
|  lock_or_box | listing_address2 | character varying | 50 | YES |  | varchar
|  lock_or_box | listing_city | character varying | 50 | YES |  | varchar
|  lock_or_box | listing_country | character varying | 2 | YES |  | varchar
|  lock_or_box | listing_id | character varying | 255 | YES |  | varchar
|  lock_or_box | listing_key | character varying | 255 | YES |  | varchar
|  lock_or_box | listing_latitude | numeric |  | YES |  | numeric
|  lock_or_box | listing_longitude | numeric |  | YES |  | numeric
|  lock_or_box | listing_postal_code | character varying | 10 | YES |  | varchar
|  lock_or_box | listing_postal_code_plus4 | character varying | 4 | YES |  | varchar
|  lock_or_box | listing_state_or_province | character varying | 2 | YES |  | varchar
|  lock_or_box | listing_time_zone | character varying | 150 | YES |  | varchar
|  lock_or_box | lock_or_box_access_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  lock_or_box | lock_or_box_access_type | ARRAY |  | YES |  | _text
|  lock_or_box | lock_or_box_id | character varying | 25 | YES |  | varchar
|  lock_or_box | lock_or_box_installed_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  lock_or_box | lock_or_box_key | character varying | 255 | YES |  | varchar
|  lock_or_box | lock_or_box_originating_system_id | character varying | 25 | YES |  | varchar
|  lock_or_box | lock_or_box_originating_system_key | character varying | 255 | YES |  | varchar
|  lock_or_box | lock_or_box_originating_system_name | character varying | 255 | YES |  | varchar
|  lock_or_box | lock_or_box_source_system_id | character varying | 25 | YES |  | varchar
|  lock_or_box | lock_or_box_source_system_key | character varying | 255 | YES |  | varchar
|  lock_or_box | lock_or_box_source_system_name | character varying | 255 | YES |  | varchar
|  lock_or_box | modification_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  lock_or_box | notes | character varying | 1024 | YES |  | varchar
|  lock_or_box | originating_system | bigint |  | YES |  | int8
|  lock_or_box | showing_agent | bigint |  | YES |  | int8
|  lock_or_box | showing_agent_aor | character varying | 50 | YES |  | varchar
|  lock_or_box | showing_agent_email | character varying | 80 | YES |  | varchar
|  lock_or_box | showing_agent_first_name | character varying | 50 | YES |  | varchar
|  lock_or_box | showing_agent_full_name | character varying | 150 | YES |  | varchar
|  lock_or_box | showing_agent_id | character varying | 25 | YES |  | varchar
|  lock_or_box | showing_agent_last_name | character varying | 50 | YES |  | varchar
|  lock_or_box | showing_agent_mls_id | character varying | 25 | YES |  | varchar
|  lock_or_box | showing_agent_phone | character varying | 16 | YES |  | varchar
|  lock_or_box | showing_agent_phone_ext | character varying | 10 | YES |  | varchar
|  lock_or_box | showing_office | bigint |  | YES |  | int8
|  lock_or_box | showing_office_id | character varying | 25 | YES |  | varchar
|  lock_or_box | showing_office_name | character varying | 255 | YES |  | varchar
|  lock_or_box | showing_office_phone | character varying | 16 | YES |  | varchar
|  lock_or_box | source_system | bigint |  | YES |  | int8
|  lock_or_box | created_at | timestamp with time zone |  | YES | now() | timestamptz
|  lock_or_box | updated_at | timestamp with time zone |  | YES | now() | timestamptz
|  lookup | id | bigint |  | NO | nextval('lookup_id_seq'::regclass) | int8
|  lookup | mls_id | integer |  | NO |  | int4
|  lookup | legacy_o_data_value | text |  | YES |  | text
|  lookup | lookup_key | text |  | YES |  | text
|  lookup | lookup_name | text |  | YES |  | text
|  lookup | lookup_value | text |  | YES |  | text
|  lookup | modification_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  lookup | standard_lookup_value | text |  | YES |  | text
|  lookup | created_at | timestamp with time zone |  | YES | now() | timestamptz
|  lookup | updated_at | timestamp with time zone |  | YES | now() | timestamptz
|  media | id | bigint |  | NO | nextval('media_id_seq'::regclass) | int8
|  media | mls_id | integer |  | NO |  | int4
|  media | changed_by_member | bigint |  | YES |  | int8
|  media | changed_by_member_id | character varying | 25 | YES |  | varchar
|  media | changed_by_member_key | character varying | 255 | YES |  | varchar
|  media | class_name | character varying | 50 | YES |  | varchar
|  media | history_transactional | jsonb |  | YES |  | jsonb
|  media | image_height | numeric |  | YES |  | numeric
|  media | image_of | character varying | 50 | YES |  | varchar
|  media | image_size_description | character varying | 50 | YES |  | varchar
|  media | image_width | numeric |  | YES |  | numeric
|  media | long_description | character varying | 1024 | YES |  | varchar
|  media | media_alteration | ARRAY |  | YES |  | _text
|  media | media_category | character varying | 50 | YES |  | varchar
|  media | media_html | character varying | 8500 | YES |  | varchar
|  media | media_key | character varying | 255 | YES |  | varchar
|  media | media_modification_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  media | media_object_id | character varying | 255 | YES |  | varchar
|  media | media_status | character varying | 50 | YES |  | varchar
|  media | media_type | character varying | 50 | YES |  | varchar
|  media | media_url | character varying | 8000 | YES |  | varchar
|  media | modification_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  media | order | numeric |  | YES |  | numeric
|  media | originating_system | bigint |  | YES |  | int8
|  media | originating_system_id | character varying | 25 | YES |  | varchar
|  media | originating_system_media_key | character varying | 255 | YES |  | varchar
|  media | originating_system_name | character varying | 255 | YES |  | varchar
|  media | originating_system_resource_record_id | character varying | 255 | YES |  | varchar
|  media | originating_system_resource_record_key | character varying | 255 | YES |  | varchar
|  media | originating_system_resource_record_system_id | character varying | 25 | YES |  | varchar
|  media | permission | ARRAY |  | YES |  | _text
|  media | preferred_photo_yn | boolean |  | YES |  | bool
|  media | resource_name | character varying | 50 | YES |  | varchar
|  media | resource_record_id | character varying | 255 | YES |  | varchar
|  media | resource_record_key | character varying | 255 | YES |  | varchar
|  media | short_description | character varying | 50 | YES |  | varchar
|  media | source_system | bigint |  | YES |  | int8
|  media | source_system_id | character varying | 25 | YES |  | varchar
|  media | source_system_media_key | character varying | 255 | YES |  | varchar
|  media | source_system_name | character varying | 255 | YES |  | varchar
|  media | source_system_resource_record_id | character varying | 255 | YES |  | varchar
|  media | source_system_resource_record_key | character varying | 255 | YES |  | varchar
|  media | source_system_resource_record_system_id | character varying | 25 | YES |  | varchar
|  media | image_embedding | USER-DEFINED |  | YES |  | vector
|  media | created_at | timestamp with time zone |  | YES | now() | timestamptz
|  media | updated_at | timestamp with time zone |  | YES | now() | timestamptz
|  media_actris | id | bigint |  | NO | nextval('media_id_seq'::regclass) | int8
|  media_actris | mls_id | integer |  | NO |  | int4
|  media_actris | changed_by_member | bigint |  | YES |  | int8
|  media_actris | changed_by_member_id | character varying | 25 | YES |  | varchar
|  media_actris | changed_by_member_key | character varying | 255 | YES |  | varchar
|  media_actris | class_name | character varying | 50 | YES |  | varchar
|  media_actris | history_transactional | jsonb |  | YES |  | jsonb
|  media_actris | image_height | numeric |  | YES |  | numeric
|  media_actris | image_of | character varying | 50 | YES |  | varchar
|  media_actris | image_size_description | character varying | 50 | YES |  | varchar
|  media_actris | image_width | numeric |  | YES |  | numeric
|  media_actris | long_description | character varying | 1024 | YES |  | varchar
|  media_actris | media_alteration | ARRAY |  | YES |  | _text
|  media_actris | media_category | character varying | 50 | YES |  | varchar
|  media_actris | media_html | character varying | 8500 | YES |  | varchar
|  media_actris | media_key | character varying | 255 | YES |  | varchar
|  media_actris | media_modification_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  media_actris | media_object_id | character varying | 255 | YES |  | varchar
|  media_actris | media_status | character varying | 50 | YES |  | varchar
|  media_actris | media_type | character varying | 50 | YES |  | varchar
|  media_actris | media_url | character varying | 8000 | YES |  | varchar
|  media_actris | modification_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  media_actris | order | numeric |  | YES |  | numeric
|  media_actris | originating_system | bigint |  | YES |  | int8
|  media_actris | originating_system_id | character varying | 25 | YES |  | varchar
|  media_actris | originating_system_media_key | character varying | 255 | YES |  | varchar
|  media_actris | originating_system_name | character varying | 255 | YES |  | varchar
|  media_actris | originating_system_resource_record_id | character varying | 255 | YES |  | varchar
|  media_actris | originating_system_resource_record_key | character varying | 255 | YES |  | varchar
|  media_actris | originating_system_resource_record_system_id | character varying | 25 | YES |  | varchar
|  media_actris | permission | ARRAY |  | YES |  | _text
|  media_actris | preferred_photo_yn | boolean |  | YES |  | bool
|  media_actris | resource_name | character varying | 50 | YES |  | varchar
|  media_actris | resource_record_id | character varying | 255 | YES |  | varchar
|  media_actris | resource_record_key | character varying | 255 | YES |  | varchar
|  media_actris | short_description | character varying | 50 | YES |  | varchar
|  media_actris | source_system | bigint |  | YES |  | int8
|  media_actris | source_system_id | character varying | 25 | YES |  | varchar
|  media_actris | source_system_media_key | character varying | 255 | YES |  | varchar
|  media_actris | source_system_name | character varying | 255 | YES |  | varchar
|  media_actris | source_system_resource_record_id | character varying | 255 | YES |  | varchar
|  media_actris | source_system_resource_record_key | character varying | 255 | YES |  | varchar
|  media_actris | source_system_resource_record_system_id | character varying | 25 | YES |  | varchar
|  media_actris | image_embedding | USER-DEFINED |  | YES |  | vector
|  media_actris | created_at | timestamp with time zone |  | YES | now() | timestamptz
|  media_actris | updated_at | timestamp with time zone |  | YES | now() | timestamptz
|  media_mred | id | bigint |  | NO | nextval('media_id_seq'::regclass) | int8
|  media_mred | mls_id | integer |  | NO |  | int4
|  media_mred | changed_by_member | bigint |  | YES |  | int8
|  media_mred | changed_by_member_id | character varying | 25 | YES |  | varchar
|  media_mred | changed_by_member_key | character varying | 255 | YES |  | varchar
|  media_mred | class_name | character varying | 50 | YES |  | varchar
|  media_mred | history_transactional | jsonb |  | YES |  | jsonb
|  media_mred | image_height | numeric |  | YES |  | numeric
|  media_mred | image_of | character varying | 50 | YES |  | varchar
|  media_mred | image_size_description | character varying | 50 | YES |  | varchar
|  media_mred | image_width | numeric |  | YES |  | numeric
|  media_mred | long_description | character varying | 1024 | YES |  | varchar
|  media_mred | media_alteration | ARRAY |  | YES |  | _text
|  media_mred | media_category | character varying | 50 | YES |  | varchar
|  media_mred | media_html | character varying | 8500 | YES |  | varchar
|  media_mred | media_key | character varying | 255 | YES |  | varchar
|  media_mred | media_modification_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  media_mred | media_object_id | character varying | 255 | YES |  | varchar
|  media_mred | media_status | character varying | 50 | YES |  | varchar
|  media_mred | media_type | character varying | 50 | YES |  | varchar
|  media_mred | media_url | character varying | 8000 | YES |  | varchar
|  media_mred | modification_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  media_mred | order | numeric |  | YES |  | numeric
|  media_mred | originating_system | bigint |  | YES |  | int8
|  media_mred | originating_system_id | character varying | 25 | YES |  | varchar
|  media_mred | originating_system_media_key | character varying | 255 | YES |  | varchar
|  media_mred | originating_system_name | character varying | 255 | YES |  | varchar
|  media_mred | originating_system_resource_record_id | character varying | 255 | YES |  | varchar
|  media_mred | originating_system_resource_record_key | character varying | 255 | YES |  | varchar
|  media_mred | originating_system_resource_record_system_id | character varying | 25 | YES |  | varchar
|  media_mred | permission | ARRAY |  | YES |  | _text
|  media_mred | preferred_photo_yn | boolean |  | YES |  | bool
|  media_mred | resource_name | character varying | 50 | YES |  | varchar
|  media_mred | resource_record_id | character varying | 255 | YES |  | varchar
|  media_mred | resource_record_key | character varying | 255 | YES |  | varchar
|  media_mred | short_description | character varying | 50 | YES |  | varchar
|  media_mred | source_system | bigint |  | YES |  | int8
|  media_mred | source_system_id | character varying | 25 | YES |  | varchar
|  media_mred | source_system_media_key | character varying | 255 | YES |  | varchar
|  media_mred | source_system_name | character varying | 255 | YES |  | varchar
|  media_mred | source_system_resource_record_id | character varying | 255 | YES |  | varchar
|  media_mred | source_system_resource_record_key | character varying | 255 | YES |  | varchar
|  media_mred | source_system_resource_record_system_id | character varying | 25 | YES |  | varchar
|  media_mred | image_embedding | USER-DEFINED |  | YES |  | vector
|  media_mred | created_at | timestamp with time zone |  | YES | now() | timestamptz
|  media_mred | updated_at | timestamp with time zone |  | YES | now() | timestamptz
|  media_ntreis | id | bigint |  | NO | nextval('media_id_seq'::regclass) | int8
|  media_ntreis | mls_id | integer |  | NO |  | int4
|  media_ntreis | changed_by_member | bigint |  | YES |  | int8
|  media_ntreis | changed_by_member_id | character varying | 25 | YES |  | varchar
|  media_ntreis | changed_by_member_key | character varying | 255 | YES |  | varchar
|  media_ntreis | class_name | character varying | 50 | YES |  | varchar
|  media_ntreis | history_transactional | jsonb |  | YES |  | jsonb
|  media_ntreis | image_height | numeric |  | YES |  | numeric
|  media_ntreis | image_of | character varying | 50 | YES |  | varchar
|  media_ntreis | image_size_description | character varying | 50 | YES |  | varchar
|  media_ntreis | image_width | numeric |  | YES |  | numeric
|  media_ntreis | long_description | character varying | 1024 | YES |  | varchar
|  media_ntreis | media_alteration | ARRAY |  | YES |  | _text
|  media_ntreis | media_category | character varying | 50 | YES |  | varchar
|  media_ntreis | media_html | character varying | 8500 | YES |  | varchar
|  media_ntreis | media_key | character varying | 255 | YES |  | varchar
|  media_ntreis | media_modification_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  media_ntreis | media_object_id | character varying | 255 | YES |  | varchar
|  media_ntreis | media_status | character varying | 50 | YES |  | varchar
|  media_ntreis | media_type | character varying | 50 | YES |  | varchar
|  media_ntreis | media_url | character varying | 8000 | YES |  | varchar
|  media_ntreis | modification_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  media_ntreis | order | numeric |  | YES |  | numeric
|  media_ntreis | originating_system | bigint |  | YES |  | int8
|  media_ntreis | originating_system_id | character varying | 25 | YES |  | varchar
|  media_ntreis | originating_system_media_key | character varying | 255 | YES |  | varchar
|  media_ntreis | originating_system_name | character varying | 255 | YES |  | varchar
|  media_ntreis | originating_system_resource_record_id | character varying | 255 | YES |  | varchar
|  media_ntreis | originating_system_resource_record_key | character varying | 255 | YES |  | varchar
|  media_ntreis | originating_system_resource_record_system_id | character varying | 25 | YES |  | varchar
|  media_ntreis | permission | ARRAY |  | YES |  | _text
|  media_ntreis | preferred_photo_yn | boolean |  | YES |  | bool
|  media_ntreis | resource_name | character varying | 50 | YES |  | varchar
|  media_ntreis | resource_record_id | character varying | 255 | YES |  | varchar
|  media_ntreis | resource_record_key | character varying | 255 | YES |  | varchar
|  media_ntreis | short_description | character varying | 50 | YES |  | varchar
|  media_ntreis | source_system | bigint |  | YES |  | int8
|  media_ntreis | source_system_id | character varying | 25 | YES |  | varchar
|  media_ntreis | source_system_media_key | character varying | 255 | YES |  | varchar
|  media_ntreis | source_system_name | character varying | 255 | YES |  | varchar
|  media_ntreis | source_system_resource_record_id | character varying | 255 | YES |  | varchar
|  media_ntreis | source_system_resource_record_key | character varying | 255 | YES |  | varchar
|  media_ntreis | source_system_resource_record_system_id | character varying | 25 | YES |  | varchar
|  media_ntreis | image_embedding | USER-DEFINED |  | YES |  | vector
|  media_ntreis | created_at | timestamp with time zone |  | YES | now() | timestamptz
|  media_ntreis | updated_at | timestamp with time zone |  | YES | now() | timestamptz
|  member | id | bigint |  | NO | nextval('member_id_seq'::regclass) | int8
|  member | mls_id | integer |  | NO |  | int4
|  member | history_transactional | jsonb |  | YES |  | jsonb
|  member | job_title | character varying | 50 | YES |  | varchar
|  member | last_login_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  member | media | jsonb |  | YES |  | jsonb
|  member | member_address1 | character varying | 50 | YES |  | varchar
|  member | member_address2 | character varying | 50 | YES |  | varchar
|  member | member_alternate_id | character varying | 50 | YES |  | varchar
|  member | member_aor | character varying | 50 | YES |  | varchar
|  member | member_ao_rkey | character varying | 255 | YES |  | varchar
|  member | member_aor_mls_id | character varying | 25 | YES |  | varchar
|  member | member_association_comments | character varying | 500 | YES |  | varchar
|  member | member_billing_preference | character varying | 30 | YES |  | varchar
|  member | member_bio | character varying | 1024 | YES |  | varchar
|  member | member_carrier_route | character varying | 9 | YES |  | varchar
|  member | member_city | character varying | 50 | YES |  | varchar
|  member | member_committee_count | numeric |  | YES |  | numeric
|  member | member_country | character varying | 2 | YES |  | varchar
|  member | member_county_or_parish | character varying | 50 | YES |  | varchar
|  member | member_designation | ARRAY |  | YES |  | _text
|  member | member_direct_phone | character varying | 16 | YES |  | varchar
|  member | member_email | character varying | 80 | YES |  | varchar
|  member | member_fax | character varying | 16 | YES |  | varchar
|  member | member_first_name | character varying | 50 | YES |  | varchar
|  member | member_full_name | character varying | 150 | YES |  | varchar
|  member | member_home_phone | character varying | 16 | YES |  | varchar
|  member | member_is_assistant_to | character varying | 50 | YES |  | varchar
|  member | member_key | character varying | 255 | YES |  | varchar
|  member | member_languages | ARRAY |  | YES |  | _text
|  member | member_last_name | character varying | 50 | YES |  | varchar
|  member | member_login_id | character varying | 25 | YES |  | varchar
|  member | member_mail_opt_out_yn | boolean |  | YES |  | bool
|  member | member_middle_name | character varying | 50 | YES |  | varchar
|  member | member_mls_access_yn | boolean |  | YES |  | bool
|  member | member_mls_id | character varying | 25 | YES |  | varchar
|  member | member_mls_security_class | character varying | 25 | YES |  | varchar
|  member | member_mobile_phone | character varying | 16 | YES |  | varchar
|  member | member_name_prefix | character varying | 10 | YES |  | varchar
|  member | member_name_suffix | character varying | 10 | YES |  | varchar
|  member | member_national_association_entry_date | date |  | YES |  | date
|  member | member_national_association_id | character varying | 25 | YES |  | varchar
|  member | member_nickname | character varying | 50 | YES |  | varchar
|  member | member_office_phone | character varying | 16 | YES |  | varchar
|  member | member_office_phone_ext | character varying | 10 | YES |  | varchar
|  member | member_other_phone | jsonb |  | YES |  | jsonb
|  member | member_other_phone_type | character varying | 25 | YES |  | varchar
|  member | member_pager | character varying | 16 | YES |  | varchar
|  member | member_password | character varying | 25 | YES |  | varchar
|  member | member_phone_ttytdd | character varying | 16 | YES |  | varchar
|  member | member_postal_code | character varying | 10 | YES |  | varchar
|  member | member_postal_code_plus4 | character varying | 4 | YES |  | varchar
|  member | member_preferred_mail | character varying | 30 | YES |  | varchar
|  member | member_preferred_media | character varying | 30 | YES |  | varchar
|  member | member_preferred_phone | character varying | 16 | YES |  | varchar
|  member | member_preferred_phone_ext | character varying | 10 | YES |  | varchar
|  member | member_preferred_publication | character varying | 30 | YES |  | varchar
|  member | member_primary_aor_id | character varying | 25 | YES |  | varchar
|  member | member_social_media | jsonb |  | YES |  | jsonb
|  member | member_state_license | character varying | 50 | YES |  | varchar
|  member | member_state_license_expiration_date | date |  | YES |  | date
|  member | member_state_license_state | character varying | 2 | YES |  | varchar
|  member | member_state_license_type | character varying | 30 | YES |  | varchar
|  member | member_state_or_province | character varying | 2 | YES |  | varchar
|  member | member_status | character varying | 25 | YES |  | varchar
|  member | member_toll_free_phone | character varying | 16 | YES |  | varchar
|  member | member_transfer_date | date |  | YES |  | date
|  member | member_type | character varying | 50 | YES |  | varchar
|  member | member_voice_mail | character varying | 16 | YES |  | varchar
|  member | member_voice_mail_ext | character varying | 10 | YES |  | varchar
|  member | member_voting_precinct | character varying | 50 | YES |  | varchar
|  member | modification_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  member | office | bigint |  | YES |  | int8
|  member | office_key | character varying | 255 | YES |  | varchar
|  member | office_mls_id | character varying | 25 | YES |  | varchar
|  member | office_name | character varying | 255 | YES |  | varchar
|  member | office_national_association_id | character varying | 25 | YES |  | varchar
|  member | original_entry_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  member | originating_system | bigint |  | YES |  | int8
|  member | originating_system_id | character varying | 25 | YES |  | varchar
|  member | originating_system_member_key | character varying | 255 | YES |  | varchar
|  member | originating_system_name | character varying | 255 | YES |  | varchar
|  member | social_media_type | character varying | 25 | YES |  | varchar
|  member | source_system | bigint |  | YES |  | int8
|  member | source_system_id | character varying | 25 | YES |  | varchar
|  member | source_system_member_key | character varying | 255 | YES |  | varchar
|  member | source_system_name | character varying | 255 | YES |  | varchar
|  member | syndicate_to | ARRAY |  | YES |  | _text
|  member | unique_licensee_identifier | character varying | 255 | YES |  | varchar
|  member | created_at | timestamp with time zone |  | YES | now() | timestamptz
|  member | updated_at | timestamp with time zone |  | YES | now() | timestamptz
|  member_actris | id | bigint |  | NO | nextval('member_id_seq'::regclass) | int8
|  member_actris | mls_id | integer |  | NO |  | int4
|  member_actris | history_transactional | jsonb |  | YES |  | jsonb
|  member_actris | job_title | character varying | 50 | YES |  | varchar
|  member_actris | last_login_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  member_actris | media | jsonb |  | YES |  | jsonb
|  member_actris | member_address1 | character varying | 50 | YES |  | varchar
|  member_actris | member_address2 | character varying | 50 | YES |  | varchar
|  member_actris | member_alternate_id | character varying | 50 | YES |  | varchar
|  member_actris | member_aor | character varying | 50 | YES |  | varchar
|  member_actris | member_ao_rkey | character varying | 255 | YES |  | varchar
|  member_actris | member_aor_mls_id | character varying | 25 | YES |  | varchar
|  member_actris | member_association_comments | character varying | 500 | YES |  | varchar
|  member_actris | member_billing_preference | character varying | 30 | YES |  | varchar
|  member_actris | member_bio | character varying | 1024 | YES |  | varchar
|  member_actris | member_carrier_route | character varying | 9 | YES |  | varchar
|  member_actris | member_city | character varying | 50 | YES |  | varchar
|  member_actris | member_committee_count | numeric |  | YES |  | numeric
|  member_actris | member_country | character varying | 2 | YES |  | varchar
|  member_actris | member_county_or_parish | character varying | 50 | YES |  | varchar
|  member_actris | member_designation | ARRAY |  | YES |  | _text
|  member_actris | member_direct_phone | character varying | 16 | YES |  | varchar
|  member_actris | member_email | character varying | 80 | YES |  | varchar
|  member_actris | member_fax | character varying | 16 | YES |  | varchar
|  member_actris | member_first_name | character varying | 50 | YES |  | varchar
|  member_actris | member_full_name | character varying | 150 | YES |  | varchar
|  member_actris | member_home_phone | character varying | 16 | YES |  | varchar
|  member_actris | member_is_assistant_to | character varying | 50 | YES |  | varchar
|  member_actris | member_key | character varying | 255 | YES |  | varchar
|  member_actris | member_languages | ARRAY |  | YES |  | _text
|  member_actris | member_last_name | character varying | 50 | YES |  | varchar
|  member_actris | member_login_id | character varying | 25 | YES |  | varchar
|  member_actris | member_mail_opt_out_yn | boolean |  | YES |  | bool
|  member_actris | member_middle_name | character varying | 50 | YES |  | varchar
|  member_actris | member_mls_access_yn | boolean |  | YES |  | bool
|  member_actris | member_mls_id | character varying | 25 | YES |  | varchar
|  member_actris | member_mls_security_class | character varying | 25 | YES |  | varchar
|  member_actris | member_mobile_phone | character varying | 16 | YES |  | varchar
|  member_actris | member_name_prefix | character varying | 10 | YES |  | varchar
|  member_actris | member_name_suffix | character varying | 10 | YES |  | varchar
|  member_actris | member_national_association_entry_date | date |  | YES |  | date
|  member_actris | member_national_association_id | character varying | 25 | YES |  | varchar
|  member_actris | member_nickname | character varying | 50 | YES |  | varchar
|  member_actris | member_office_phone | character varying | 16 | YES |  | varchar
|  member_actris | member_office_phone_ext | character varying | 10 | YES |  | varchar
|  member_actris | member_other_phone | jsonb |  | YES |  | jsonb
|  member_actris | member_other_phone_type | character varying | 25 | YES |  | varchar
|  member_actris | member_pager | character varying | 16 | YES |  | varchar
|  member_actris | member_password | character varying | 25 | YES |  | varchar
|  member_actris | member_phone_ttytdd | character varying | 16 | YES |  | varchar
|  member_actris | member_postal_code | character varying | 10 | YES |  | varchar
|  member_actris | member_postal_code_plus4 | character varying | 4 | YES |  | varchar
|  member_actris | member_preferred_mail | character varying | 30 | YES |  | varchar
|  member_actris | member_preferred_media | character varying | 30 | YES |  | varchar
|  member_actris | member_preferred_phone | character varying | 16 | YES |  | varchar
|  member_actris | member_preferred_phone_ext | character varying | 10 | YES |  | varchar
|  member_actris | member_preferred_publication | character varying | 30 | YES |  | varchar
|  member_actris | member_primary_aor_id | character varying | 25 | YES |  | varchar
|  member_actris | member_social_media | jsonb |  | YES |  | jsonb
|  member_actris | member_state_license | character varying | 50 | YES |  | varchar
|  member_actris | member_state_license_expiration_date | date |  | YES |  | date
|  member_actris | member_state_license_state | character varying | 2 | YES |  | varchar
|  member_actris | member_state_license_type | character varying | 30 | YES |  | varchar
|  member_actris | member_state_or_province | character varying | 2 | YES |  | varchar
|  member_actris | member_status | character varying | 25 | YES |  | varchar
|  member_actris | member_toll_free_phone | character varying | 16 | YES |  | varchar
|  member_actris | member_transfer_date | date |  | YES |  | date
|  member_actris | member_type | character varying | 50 | YES |  | varchar
|  member_actris | member_voice_mail | character varying | 16 | YES |  | varchar
|  member_actris | member_voice_mail_ext | character varying | 10 | YES |  | varchar
|  member_actris | member_voting_precinct | character varying | 50 | YES |  | varchar
|  member_actris | modification_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  member_actris | office | bigint |  | YES |  | int8
|  member_actris | office_key | character varying | 255 | YES |  | varchar
|  member_actris | office_mls_id | character varying | 25 | YES |  | varchar
|  member_actris | office_name | character varying | 255 | YES |  | varchar
|  member_actris | office_national_association_id | character varying | 25 | YES |  | varchar
|  member_actris | original_entry_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  member_actris | originating_system | bigint |  | YES |  | int8
|  member_actris | originating_system_id | character varying | 25 | YES |  | varchar
|  member_actris | originating_system_member_key | character varying | 255 | YES |  | varchar
|  member_actris | originating_system_name | character varying | 255 | YES |  | varchar
|  member_actris | social_media_type | character varying | 25 | YES |  | varchar
|  member_actris | source_system | bigint |  | YES |  | int8
|  member_actris | source_system_id | character varying | 25 | YES |  | varchar
|  member_actris | source_system_member_key | character varying | 255 | YES |  | varchar
|  member_actris | source_system_name | character varying | 255 | YES |  | varchar
|  member_actris | syndicate_to | ARRAY |  | YES |  | _text
|  member_actris | unique_licensee_identifier | character varying | 255 | YES |  | varchar
|  member_actris | created_at | timestamp with time zone |  | YES | now() | timestamptz
|  member_actris | updated_at | timestamp with time zone |  | YES | now() | timestamptz
|  member_association | id | bigint |  | NO | nextval('member_association_id_seq'::regclass) | int8
|  member_association | mls_id | integer |  | NO |  | int4
|  member_association | association | bigint |  | YES |  | int8
|  member_association | association_key | character varying | 255 | YES |  | varchar
|  member_association | association_mls_id | character varying | 25 | YES |  | varchar
|  member_association | association_national_association_id | character varying | 25 | YES |  | varchar
|  member_association | association_staff_yn | boolean |  | YES |  | bool
|  member_association | history_transactional | jsonb |  | YES |  | jsonb
|  member_association | member | bigint |  | YES |  | int8
|  member_association | member_association_bill_status | character varying | 25 | YES |  | varchar
|  member_association | member_association_bill_status_description | character varying | 100 | YES |  | varchar
|  member_association | member_association_dues_paid_date | date |  | YES |  | date
|  member_association | member_association_join_date | date |  | YES |  | date
|  member_association | member_association_modification_date_time | timestamp with time zone |  | YES |  | timestamptz
|  member_association | member_association_orientation_date | date |  | YES |  | date
|  member_association | member_association_primary_indicator | character varying | 20 | YES |  | varchar
|  member_association | member_association_status | character varying | 25 | YES |  | varchar
|  member_association | member_association_status_date | date |  | YES |  | date
|  member_association | member_key | character varying | 255 | YES |  | varchar
|  member_association | member_local_dues_waived_yn | boolean |  | YES |  | bool
|  member_association | member_mls_id | character varying | 25 | YES |  | varchar
|  member_association | member_national_dues_waived_yn | boolean |  | YES |  | bool
|  member_association | member_statel_dues_waived_yn | boolean |  | YES |  | bool
|  member_association | modification_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  member_association | original_entry_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  member_association | originating_system | bigint |  | YES |  | int8
|  member_association | originating_system_id | character varying | 25 | YES |  | varchar
|  member_association | originating_system_member_key | character varying | 255 | YES |  | varchar
|  member_association | originating_system_name | character varying | 255 | YES |  | varchar
|  member_association | source_system | bigint |  | YES |  | int8
|  member_association | source_system_id | character varying | 25 | YES |  | varchar
|  member_association | source_system_member_key | character varying | 255 | YES |  | varchar
|  member_association | source_system_name | character varying | 255 | YES |  | varchar
|  member_association | created_at | timestamp with time zone |  | YES | now() | timestamptz
|  member_association | updated_at | timestamp with time zone |  | YES | now() | timestamptz
|  member_mred | id | bigint |  | NO | nextval('member_id_seq'::regclass) | int8
|  member_mred | mls_id | integer |  | NO |  | int4
|  member_mred | history_transactional | jsonb |  | YES |  | jsonb
|  member_mred | job_title | character varying | 50 | YES |  | varchar
|  member_mred | last_login_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  member_mred | media | jsonb |  | YES |  | jsonb
|  member_mred | member_address1 | character varying | 50 | YES |  | varchar
|  member_mred | member_address2 | character varying | 50 | YES |  | varchar
|  member_mred | member_alternate_id | character varying | 50 | YES |  | varchar
|  member_mred | member_aor | character varying | 50 | YES |  | varchar
|  member_mred | member_ao_rkey | character varying | 255 | YES |  | varchar
|  member_mred | member_aor_mls_id | character varying | 25 | YES |  | varchar
|  member_mred | member_association_comments | character varying | 500 | YES |  | varchar
|  member_mred | member_billing_preference | character varying | 30 | YES |  | varchar
|  member_mred | member_bio | character varying | 1024 | YES |  | varchar
|  member_mred | member_carrier_route | character varying | 9 | YES |  | varchar
|  member_mred | member_city | character varying | 50 | YES |  | varchar
|  member_mred | member_committee_count | numeric |  | YES |  | numeric
|  member_mred | member_country | character varying | 2 | YES |  | varchar
|  member_mred | member_county_or_parish | character varying | 50 | YES |  | varchar
|  member_mred | member_designation | ARRAY |  | YES |  | _text
|  member_mred | member_direct_phone | character varying | 16 | YES |  | varchar
|  member_mred | member_email | character varying | 80 | YES |  | varchar
|  member_mred | member_fax | character varying | 16 | YES |  | varchar
|  member_mred | member_first_name | character varying | 50 | YES |  | varchar
|  member_mred | member_full_name | character varying | 150 | YES |  | varchar
|  member_mred | member_home_phone | character varying | 16 | YES |  | varchar
|  member_mred | member_is_assistant_to | character varying | 50 | YES |  | varchar
|  member_mred | member_key | character varying | 255 | YES |  | varchar
|  member_mred | member_languages | ARRAY |  | YES |  | _text
|  member_mred | member_last_name | character varying | 50 | YES |  | varchar
|  member_mred | member_login_id | character varying | 25 | YES |  | varchar
|  member_mred | member_mail_opt_out_yn | boolean |  | YES |  | bool
|  member_mred | member_middle_name | character varying | 50 | YES |  | varchar
|  member_mred | member_mls_access_yn | boolean |  | YES |  | bool
|  member_mred | member_mls_id | character varying | 25 | YES |  | varchar
|  member_mred | member_mls_security_class | character varying | 25 | YES |  | varchar
|  member_mred | member_mobile_phone | character varying | 16 | YES |  | varchar
|  member_mred | member_name_prefix | character varying | 10 | YES |  | varchar
|  member_mred | member_name_suffix | character varying | 10 | YES |  | varchar
|  member_mred | member_national_association_entry_date | date |  | YES |  | date
|  member_mred | member_national_association_id | character varying | 25 | YES |  | varchar
|  member_mred | member_nickname | character varying | 50 | YES |  | varchar
|  member_mred | member_office_phone | character varying | 16 | YES |  | varchar
|  member_mred | member_office_phone_ext | character varying | 10 | YES |  | varchar
|  member_mred | member_other_phone | jsonb |  | YES |  | jsonb
|  member_mred | member_other_phone_type | character varying | 25 | YES |  | varchar
|  member_mred | member_pager | character varying | 16 | YES |  | varchar
|  member_mred | member_password | character varying | 25 | YES |  | varchar
|  member_mred | member_phone_ttytdd | character varying | 16 | YES |  | varchar
|  member_mred | member_postal_code | character varying | 10 | YES |  | varchar
|  member_mred | member_postal_code_plus4 | character varying | 4 | YES |  | varchar
|  member_mred | member_preferred_mail | character varying | 30 | YES |  | varchar
|  member_mred | member_preferred_media | character varying | 30 | YES |  | varchar
|  member_mred | member_preferred_phone | character varying | 16 | YES |  | varchar
|  member_mred | member_preferred_phone_ext | character varying | 10 | YES |  | varchar
|  member_mred | member_preferred_publication | character varying | 30 | YES |  | varchar
|  member_mred | member_primary_aor_id | character varying | 25 | YES |  | varchar
|  member_mred | member_social_media | jsonb |  | YES |  | jsonb
|  member_mred | member_state_license | character varying | 50 | YES |  | varchar
|  member_mred | member_state_license_expiration_date | date |  | YES |  | date
|  member_mred | member_state_license_state | character varying | 2 | YES |  | varchar
|  member_mred | member_state_license_type | character varying | 30 | YES |  | varchar
|  member_mred | member_state_or_province | character varying | 2 | YES |  | varchar
|  member_mred | member_status | character varying | 25 | YES |  | varchar
|  member_mred | member_toll_free_phone | character varying | 16 | YES |  | varchar
|  member_mred | member_transfer_date | date |  | YES |  | date
|  member_mred | member_type | character varying | 50 | YES |  | varchar
|  member_mred | member_voice_mail | character varying | 16 | YES |  | varchar
|  member_mred | member_voice_mail_ext | character varying | 10 | YES |  | varchar
|  member_mred | member_voting_precinct | character varying | 50 | YES |  | varchar
|  member_mred | modification_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  member_mred | office | bigint |  | YES |  | int8
|  member_mred | office_key | character varying | 255 | YES |  | varchar
|  member_mred | office_mls_id | character varying | 25 | YES |  | varchar
|  member_mred | office_name | character varying | 255 | YES |  | varchar
|  member_mred | office_national_association_id | character varying | 25 | YES |  | varchar
|  member_mred | original_entry_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  member_mred | originating_system | bigint |  | YES |  | int8
|  member_mred | originating_system_id | character varying | 25 | YES |  | varchar
|  member_mred | originating_system_member_key | character varying | 255 | YES |  | varchar
|  member_mred | originating_system_name | character varying | 255 | YES |  | varchar
|  member_mred | social_media_type | character varying | 25 | YES |  | varchar
|  member_mred | source_system | bigint |  | YES |  | int8
|  member_mred | source_system_id | character varying | 25 | YES |  | varchar
|  member_mred | source_system_member_key | character varying | 255 | YES |  | varchar
|  member_mred | source_system_name | character varying | 255 | YES |  | varchar
|  member_mred | syndicate_to | ARRAY |  | YES |  | _text
|  member_mred | unique_licensee_identifier | character varying | 255 | YES |  | varchar
|  member_mred | created_at | timestamp with time zone |  | YES | now() | timestamptz
|  member_mred | updated_at | timestamp with time zone |  | YES | now() | timestamptz
|  member_ntreis | id | bigint |  | NO | nextval('member_id_seq'::regclass) | int8
|  member_ntreis | mls_id | integer |  | NO |  | int4
|  member_ntreis | history_transactional | jsonb |  | YES |  | jsonb
|  member_ntreis | job_title | character varying | 50 | YES |  | varchar
|  member_ntreis | last_login_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  member_ntreis | media | jsonb |  | YES |  | jsonb
|  member_ntreis | member_address1 | character varying | 50 | YES |  | varchar
|  member_ntreis | member_address2 | character varying | 50 | YES |  | varchar
|  member_ntreis | member_alternate_id | character varying | 50 | YES |  | varchar
|  member_ntreis | member_aor | character varying | 50 | YES |  | varchar
|  member_ntreis | member_ao_rkey | character varying | 255 | YES |  | varchar
|  member_ntreis | member_aor_mls_id | character varying | 25 | YES |  | varchar
|  member_ntreis | member_association_comments | character varying | 500 | YES |  | varchar
|  member_ntreis | member_billing_preference | character varying | 30 | YES |  | varchar
|  member_ntreis | member_bio | character varying | 1024 | YES |  | varchar
|  member_ntreis | member_carrier_route | character varying | 9 | YES |  | varchar
|  member_ntreis | member_city | character varying | 50 | YES |  | varchar
|  member_ntreis | member_committee_count | numeric |  | YES |  | numeric
|  member_ntreis | member_country | character varying | 2 | YES |  | varchar
|  member_ntreis | member_county_or_parish | character varying | 50 | YES |  | varchar
|  member_ntreis | member_designation | ARRAY |  | YES |  | _text
|  member_ntreis | member_direct_phone | character varying | 16 | YES |  | varchar
|  member_ntreis | member_email | character varying | 80 | YES |  | varchar
|  member_ntreis | member_fax | character varying | 16 | YES |  | varchar
|  member_ntreis | member_first_name | character varying | 50 | YES |  | varchar
|  member_ntreis | member_full_name | character varying | 150 | YES |  | varchar
|  member_ntreis | member_home_phone | character varying | 16 | YES |  | varchar
|  member_ntreis | member_is_assistant_to | character varying | 50 | YES |  | varchar
|  member_ntreis | member_key | character varying | 255 | YES |  | varchar
|  member_ntreis | member_languages | ARRAY |  | YES |  | _text
|  member_ntreis | member_last_name | character varying | 50 | YES |  | varchar
|  member_ntreis | member_login_id | character varying | 25 | YES |  | varchar
|  member_ntreis | member_mail_opt_out_yn | boolean |  | YES |  | bool
|  member_ntreis | member_middle_name | character varying | 50 | YES |  | varchar
|  member_ntreis | member_mls_access_yn | boolean |  | YES |  | bool
|  member_ntreis | member_mls_id | character varying | 25 | YES |  | varchar
|  member_ntreis | member_mls_security_class | character varying | 25 | YES |  | varchar
|  member_ntreis | member_mobile_phone | character varying | 16 | YES |  | varchar
|  member_ntreis | member_name_prefix | character varying | 10 | YES |  | varchar
|  member_ntreis | member_name_suffix | character varying | 10 | YES |  | varchar
|  member_ntreis | member_national_association_entry_date | date |  | YES |  | date
|  member_ntreis | member_national_association_id | character varying | 25 | YES |  | varchar
|  member_ntreis | member_nickname | character varying | 50 | YES |  | varchar
|  member_ntreis | member_office_phone | character varying | 16 | YES |  | varchar
|  member_ntreis | member_office_phone_ext | character varying | 10 | YES |  | varchar
|  member_ntreis | member_other_phone | jsonb |  | YES |  | jsonb
|  member_ntreis | member_other_phone_type | character varying | 25 | YES |  | varchar
|  member_ntreis | member_pager | character varying | 16 | YES |  | varchar
|  member_ntreis | member_password | character varying | 25 | YES |  | varchar
|  member_ntreis | member_phone_ttytdd | character varying | 16 | YES |  | varchar
|  member_ntreis | member_postal_code | character varying | 10 | YES |  | varchar
|  member_ntreis | member_postal_code_plus4 | character varying | 4 | YES |  | varchar
|  member_ntreis | member_preferred_mail | character varying | 30 | YES |  | varchar
|  member_ntreis | member_preferred_media | character varying | 30 | YES |  | varchar
|  member_ntreis | member_preferred_phone | character varying | 16 | YES |  | varchar
|  member_ntreis | member_preferred_phone_ext | character varying | 10 | YES |  | varchar
|  member_ntreis | member_preferred_publication | character varying | 30 | YES |  | varchar
|  member_ntreis | member_primary_aor_id | character varying | 25 | YES |  | varchar
|  member_ntreis | member_social_media | jsonb |  | YES |  | jsonb
|  member_ntreis | member_state_license | character varying | 50 | YES |  | varchar
|  member_ntreis | member_state_license_expiration_date | date |  | YES |  | date
|  member_ntreis | member_state_license_state | character varying | 2 | YES |  | varchar
|  member_ntreis | member_state_license_type | character varying | 30 | YES |  | varchar
|  member_ntreis | member_state_or_province | character varying | 2 | YES |  | varchar
|  member_ntreis | member_status | character varying | 25 | YES |  | varchar
|  member_ntreis | member_toll_free_phone | character varying | 16 | YES |  | varchar
|  member_ntreis | member_transfer_date | date |  | YES |  | date
|  member_ntreis | member_type | character varying | 50 | YES |  | varchar
|  member_ntreis | member_voice_mail | character varying | 16 | YES |  | varchar
|  member_ntreis | member_voice_mail_ext | character varying | 10 | YES |  | varchar
|  member_ntreis | member_voting_precinct | character varying | 50 | YES |  | varchar
|  member_ntreis | modification_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  member_ntreis | office | bigint |  | YES |  | int8
|  member_ntreis | office_key | character varying | 255 | YES |  | varchar
|  member_ntreis | office_mls_id | character varying | 25 | YES |  | varchar
|  member_ntreis | office_name | character varying | 255 | YES |  | varchar
|  member_ntreis | office_national_association_id | character varying | 25 | YES |  | varchar
|  member_ntreis | original_entry_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  member_ntreis | originating_system | bigint |  | YES |  | int8
|  member_ntreis | originating_system_id | character varying | 25 | YES |  | varchar
|  member_ntreis | originating_system_member_key | character varying | 255 | YES |  | varchar
|  member_ntreis | originating_system_name | character varying | 255 | YES |  | varchar
|  member_ntreis | social_media_type | character varying | 25 | YES |  | varchar
|  member_ntreis | source_system | bigint |  | YES |  | int8
|  member_ntreis | source_system_id | character varying | 25 | YES |  | varchar
|  member_ntreis | source_system_member_key | character varying | 255 | YES |  | varchar
|  member_ntreis | source_system_name | character varying | 255 | YES |  | varchar
|  member_ntreis | syndicate_to | ARRAY |  | YES |  | _text
|  member_ntreis | unique_licensee_identifier | character varying | 255 | YES |  | varchar
|  member_ntreis | created_at | timestamp with time zone |  | YES | now() | timestamptz
|  member_ntreis | updated_at | timestamp with time zone |  | YES | now() | timestamptz
|  member_state_license | id | bigint |  | NO | nextval('member_state_license_id_seq'::regclass) | int8
|  member_state_license | mls_id | integer |  | NO |  | int4
|  member_state_license | history_transactional | jsonb |  | YES |  | jsonb
|  member_state_license | member | bigint |  | YES |  | int8
|  member_state_license | member_key | character varying | 255 | YES |  | varchar
|  member_state_license | member_mls_id | character varying | 25 | YES |  | varchar
|  member_state_license | member_state_license | character varying | 50 | YES |  | varchar
|  member_state_license | member_state_license_expiration_date | date |  | YES |  | date
|  member_state_license | member_state_license_key | character varying | 255 | YES |  | varchar
|  member_state_license | member_state_license_state | character varying | 2 | YES |  | varchar
|  member_state_license | member_state_license_type | character varying | 30 | YES |  | varchar
|  member_state_license | modification_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  member_state_license | created_at | timestamp with time zone |  | YES | now() | timestamptz
|  member_state_license | updated_at | timestamp with time zone |  | YES | now() | timestamptz
|  mls | id | integer |  | NO | nextval('mls_id_seq'::regclass) | int4
|  mls | name | character varying | 255 | NO |  | varchar
|  mls | short_name | character varying | 50 | NO |  | varchar
|  mls | state | character varying | 2 | YES |  | varchar
|  mls | region | character varying | 255 | YES |  | varchar
|  mls | is_active | boolean |  | YES | true | bool
|  mls | created_at | timestamp with time zone |  | YES | now() | timestamptz
|  office | id | bigint |  | NO | nextval('office_id_seq'::regclass) | int8
|  office | mls_id | integer |  | NO |  | int4
|  office | billing_office_key | character varying | 255 | YES |  | varchar
|  office | franchise_affiliation | character varying | 50 | YES |  | varchar
|  office | franchise_national_association_id | character varying | 25 | YES |  | varchar
|  office | history_transactional | jsonb |  | YES |  | jsonb
|  office | idx_office_participation_yn | boolean |  | YES |  | bool
|  office | main_office | bigint |  | YES |  | int8
|  office | main_office_key | character varying | 255 | YES |  | varchar
|  office | main_office_mls_id | character varying | 25 | YES |  | varchar
|  office | media | jsonb |  | YES |  | jsonb
|  office | modification_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  office | number_of_branches | numeric |  | YES |  | numeric
|  office | number_of_non_member_salespersons | numeric |  | YES |  | numeric
|  office | office_address1 | character varying | 50 | YES |  | varchar
|  office | office_address2 | character varying | 50 | YES |  | varchar
|  office | office_alternate_id | character varying | 50 | YES |  | varchar
|  office | office_aor | character varying | 50 | YES |  | varchar
|  office | office_ao_rkey | character varying | 255 | YES |  | varchar
|  office | office_aor_mls_id | character varying | 25 | YES |  | varchar
|  office | office_association_comments | character varying | 500 | YES |  | varchar
|  office | office_bio | character varying | 1024 | YES |  | varchar
|  office | office_branch_type | character varying | 50 | YES |  | varchar
|  office | office_broker | bigint |  | YES |  | int8
|  office | office_broker_key | character varying | 255 | YES |  | varchar
|  office | office_broker_mls_id | character varying | 25 | YES |  | varchar
|  office | office_broker_national_association_id | character varying | 25 | YES |  | varchar
|  office | office_city | character varying | 50 | YES |  | varchar
|  office | office_corporate_license | character varying | 50 | YES |  | varchar
|  office | office_country | character varying | 2 | YES |  | varchar
|  office | office_county_or_parish | character varying | 50 | YES |  | varchar
|  office | office_email | character varying | 80 | YES |  | varchar
|  office | office_fax | character varying | 16 | YES |  | varchar
|  office | office_key | character varying | 255 | YES |  | varchar
|  office | office_mail_address1 | character varying | 50 | YES |  | varchar
|  office | office_mail_address2 | character varying | 50 | YES |  | varchar
|  office | office_mail_care_of | character varying | 30 | YES |  | varchar
|  office | office_mail_city | character varying | 50 | YES |  | varchar
|  office | office_mail_country | character varying | 2 | YES |  | varchar
|  office | office_mail_county_or_parish | character varying | 50 | YES |  | varchar
|  office | office_mail_postal_code | character varying | 5 | YES |  | varchar
|  office | office_mail_postal_code_plus4 | character varying | 4 | YES |  | varchar
|  office | office_mail_state_or_province | character varying | 2 | YES |  | varchar
|  office | office_manager | bigint |  | YES |  | int8
|  office | office_manager_key | character varying | 255 | YES |  | varchar
|  office | office_manager_mls_id | character varying | 25 | YES |  | varchar
|  office | office_mls_id | character varying | 25 | YES |  | varchar
|  office | office_name | character varying | 255 | YES |  | varchar
|  office | office_national_association_id | character varying | 25 | YES |  | varchar
|  office | office_national_association_id_insert_date | date |  | YES |  | date
|  office | office_phone | character varying | 16 | YES |  | varchar
|  office | office_phone_ext | character varying | 10 | YES |  | varchar
|  office | office_postal_code | character varying | 10 | YES |  | varchar
|  office | office_postal_code_plus4 | character varying | 4 | YES |  | varchar
|  office | office_preferred_media | character varying | 25 | YES |  | varchar
|  office | office_primary_aor_id | character varying | 25 | YES |  | varchar
|  office | office_primary_state_or_province | character varying | 2 | YES |  | varchar
|  office | office_social_media | jsonb |  | YES |  | jsonb
|  office | office_state_or_province | character varying | 2 | YES |  | varchar
|  office | office_status | character varying | 25 | YES |  | varchar
|  office | office_type | character varying | 50 | YES |  | varchar
|  office | original_entry_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  office | originating_system | bigint |  | YES |  | int8
|  office | originating_system_id | character varying | 25 | YES |  | varchar
|  office | originating_system_name | character varying | 255 | YES |  | varchar
|  office | originating_system_office_key | character varying | 255 | YES |  | varchar
|  office | other_phone | character varying | 16 | YES |  | varchar
|  office | social_media_type | character varying | 25 | YES |  | varchar
|  office | source_system | bigint |  | YES |  | int8
|  office | source_system_id | character varying | 25 | YES |  | varchar
|  office | source_system_name | character varying | 255 | YES |  | varchar
|  office | source_system_office_key | character varying | 255 | YES |  | varchar
|  office | syndicate_agent_option | character varying | 50 | YES |  | varchar
|  office | syndicate_to | ARRAY |  | YES |  | _text
|  office | virtual_office_website_yn | boolean |  | YES |  | bool
|  office | created_at | timestamp with time zone |  | YES | now() | timestamptz
|  office | updated_at | timestamp with time zone |  | YES | now() | timestamptz
|  office_association | id | bigint |  | NO | nextval('office_association_id_seq'::regclass) | int8
|  office_association | mls_id | integer |  | NO |  | int4
|  office_association | association | bigint |  | YES |  | int8
|  office_association | association_key | character varying | 255 | YES |  | varchar
|  office_association | association_mls_id | character varying | 25 | YES |  | varchar
|  office_association | association_national_association_id | character varying | 25 | YES |  | varchar
|  office_association | bill_status | character varying | 25 | YES |  | varchar
|  office_association | history_transactional | jsonb |  | YES |  | jsonb
|  office_association | join_date | date |  | YES |  | date
|  office_association | modification_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  office_association | office | bigint |  | YES |  | int8
|  office_association | office_association_primary_indicator | character varying | 25 | YES |  | varchar
|  office_association | office_association_status | character varying | 25 | YES |  | varchar
|  office_association | office_association_status_date | date |  | YES |  | date
|  office_association | office_key | character varying | 255 | YES |  | varchar
|  office_association | office_mls_id | character varying | 25 | YES |  | varchar
|  office_association | original_entry_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  office_association | originating_system | bigint |  | YES |  | int8
|  office_association | originating_system_id | character varying | 25 | YES |  | varchar
|  office_association | originating_system_member_key | character varying | 255 | YES |  | varchar
|  office_association | originating_system_name | character varying | 255 | YES |  | varchar
|  office_association | source_system | bigint |  | YES |  | int8
|  office_association | source_system_id | character varying | 25 | YES |  | varchar
|  office_association | source_system_member_key | character varying | 255 | YES |  | varchar
|  office_association | source_system_name | character varying | 255 | YES |  | varchar
|  office_association | created_at | timestamp with time zone |  | YES | now() | timestamptz
|  office_association | updated_at | timestamp with time zone |  | YES | now() | timestamptz
|  office_corporate_license | id | bigint |  | NO | nextval('office_corporate_license_id_seq'::regclass) | int8
|  office_corporate_license | mls_id | integer |  | NO |  | int4
|  office_corporate_license | history_transactional | jsonb |  | YES |  | jsonb
|  office_corporate_license | modification_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  office_corporate_license | office | bigint |  | YES |  | int8
|  office_corporate_license | office_corporate_license | character varying | 50 | YES |  | varchar
|  office_corporate_license | office_corporate_license_expiration_date | date |  | YES |  | date
|  office_corporate_license | office_corporate_license_key | character varying | 255 | YES |  | varchar
|  office_corporate_license | office_corporate_license_state | character varying | 2 | YES |  | varchar
|  office_corporate_license | office_corporate_license_type | character varying | 30 | YES |  | varchar
|  office_corporate_license | office_key | character varying | 255 | YES |  | varchar
|  office_corporate_license | office_mls_id | character varying | 25 | YES |  | varchar
|  office_corporate_license | created_at | timestamp with time zone |  | YES | now() | timestamptz
|  office_corporate_license | updated_at | timestamp with time zone |  | YES | now() | timestamptz
|  open_house | id | bigint |  | NO | nextval('open_house_id_seq'::regclass) | int8
|  open_house | mls_id | integer |  | NO |  | int4
|  open_house | appointment_required_yn | boolean |  | YES |  | bool
|  open_house | history_transactional | jsonb |  | YES |  | jsonb
|  open_house | listing | bigint |  | YES |  | int8
|  open_house | listing_id | character varying | 255 | YES |  | varchar
|  open_house | listing_key | character varying | 255 | YES |  | varchar
|  open_house | livestream_open_house_url | character varying | 8000 | YES |  | varchar
|  open_house | media | jsonb |  | YES |  | jsonb
|  open_house | modification_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  open_house | open_house_attended_by | character varying | 25 | YES |  | varchar
|  open_house | open_house_date | date |  | YES |  | date
|  open_house | open_house_end_time | timestamp with time zone |  | YES |  | timestamptz
|  open_house | open_house_id | character varying | 255 | YES |  | varchar
|  open_house | open_house_key | character varying | 255 | YES |  | varchar
|  open_house | open_house_remarks | character varying | 500 | YES |  | varchar
|  open_house | open_house_start_time | timestamp with time zone |  | YES |  | timestamptz
|  open_house | open_house_status | character varying | 25 | YES |  | varchar
|  open_house | open_house_type | character varying | 25 | YES |  | varchar
|  open_house | original_entry_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  open_house | originating_system | bigint |  | YES |  | int8
|  open_house | originating_system_id | character varying | 25 | YES |  | varchar
|  open_house | originating_system_key | character varying | 255 | YES |  | varchar
|  open_house | originating_system_name | character varying | 255 | YES |  | varchar
|  open_house | refreshments | character varying | 255 | YES |  | varchar
|  open_house | showing_agent | bigint |  | YES |  | int8
|  open_house | showing_agent_first_name | character varying | 50 | YES |  | varchar
|  open_house | showing_agent_key | character varying | 255 | YES |  | varchar
|  open_house | showing_agent_last_name | character varying | 50 | YES |  | varchar
|  open_house | showing_agent_mls_id | character varying | 25 | YES |  | varchar
|  open_house | social_media | jsonb |  | YES |  | jsonb
|  open_house | source_system | bigint |  | YES |  | int8
|  open_house | source_system_id | character varying | 25 | YES |  | varchar
|  open_house | source_system_key | character varying | 255 | YES |  | varchar
|  open_house | source_system_name | character varying | 255 | YES |  | varchar
|  open_house | created_at | timestamp with time zone |  | YES | now() | timestamptz
|  open_house | updated_at | timestamp with time zone |  | YES | now() | timestamptz
|  other_phone | id | bigint |  | NO | nextval('other_phone_id_seq'::regclass) | int8
|  other_phone | mls_id | integer |  | NO |  | int4
|  other_phone | class_name | character varying | 255 | YES |  | varchar
|  other_phone | history_transactional | jsonb |  | YES |  | jsonb
|  other_phone | modification_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  other_phone | other_phone_ext | character varying | 10 | YES |  | varchar
|  other_phone | other_phone_key | character varying | 255 | YES |  | varchar
|  other_phone | other_phone_number | character varying | 16 | YES |  | varchar
|  other_phone | other_phone_type | character varying | 25 | YES |  | varchar
|  other_phone | resource_name | character varying | 50 | YES |  | varchar
|  other_phone | resource_record_id | character varying | 255 | YES |  | varchar
|  other_phone | resource_record_key | character varying | 255 | YES |  | varchar
|  other_phone | created_at | timestamp with time zone |  | YES | now() | timestamptz
|  other_phone | updated_at | timestamp with time zone |  | YES | now() | timestamptz
|  ouid | id | bigint |  | NO | nextval('ouid_id_seq'::regclass) | int8
|  ouid | mls_id | integer |  | NO |  | int4
|  ouid | changed_by_member_id | character varying | 25 | YES |  | varchar
|  ouid | changed_by_member_key | character varying | 255 | YES |  | varchar
|  ouid | modification_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  ouid | organization_address1 | character varying | 50 | YES |  | varchar
|  ouid | organization_address2 | character varying | 50 | YES |  | varchar
|  ouid | organization_aor | character varying | 50 | YES |  | varchar
|  ouid | organization_aor_ouid | character varying | 25 | YES |  | varchar
|  ouid | organization_aor_ouid_key | character varying | 255 | YES |  | varchar
|  ouid | organization_carrier_route | character varying | 9 | YES |  | varchar
|  ouid | organization_city | character varying | 50 | YES |  | varchar
|  ouid | organization_comments | character varying | 500 | YES |  | varchar
|  ouid | organization_contact_email | character varying | 80 | YES |  | varchar
|  ouid | organization_contact_fax | character varying | 16 | YES |  | varchar
|  ouid | organization_contact_first_name | character varying | 50 | YES |  | varchar
|  ouid | organization_contact_full_name | character varying | 150 | YES |  | varchar
|  ouid | organization_contact_job_title | character varying | 50 | YES |  | varchar
|  ouid | organization_contact_last_name | character varying | 50 | YES |  | varchar
|  ouid | organization_contact_middle_name | character varying | 50 | YES |  | varchar
|  ouid | organization_contact_name_prefix | character varying | 10 | YES |  | varchar
|  ouid | organization_contact_name_suffix | character varying | 10 | YES |  | varchar
|  ouid | organization_contact_phone | character varying | 16 | YES |  | varchar
|  ouid | organization_contact_phone_ext | character varying | 10 | YES |  | varchar
|  ouid | organization_country | character varying | 2 | YES |  | varchar
|  ouid | organization_county_or_parish | character varying | 50 | YES |  | varchar
|  ouid | organization_member_count | numeric |  | YES |  | numeric
|  ouid | organization_mls_code | character varying | 25 | YES |  | varchar
|  ouid | organization_mls_vendor_name | character varying | 255 | YES |  | varchar
|  ouid | organization_mls_vendor_ouid | character varying | 25 | YES |  | varchar
|  ouid | organization_name | character varying | 255 | YES |  | varchar
|  ouid | organization_national_association_id | character varying | 25 | YES |  | varchar
|  ouid | organization_postal_code | character varying | 10 | YES |  | varchar
|  ouid | organization_postal_code_plus4 | character varying | 4 | YES |  | varchar
|  ouid | organization_social_media | jsonb |  | YES |  | jsonb
|  ouid | organization_social_media_type | character varying | 25 | YES |  | varchar
|  ouid | organization_state_license | character varying | 50 | YES |  | varchar
|  ouid | organization_state_license_state | character varying | 2 | YES |  | varchar
|  ouid | organization_state_or_province | character varying | 2 | YES |  | varchar
|  ouid | organization_status | boolean |  | YES |  | bool
|  ouid | organization_status_change_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  ouid | organization_type | character varying | 25 | YES |  | varchar
|  ouid | organization_unique_id | character varying | 25 | YES |  | varchar
|  ouid | organization_unique_id_key | character varying | 255 | YES |  | varchar
|  ouid | original_entry_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  ouid | created_at | timestamp with time zone |  | YES | now() | timestamptz
|  ouid | updated_at | timestamp with time zone |  | YES | now() | timestamptz
|  property | id | bigint |  | NO | nextval('property_id_seq'::regclass) | int8
|  property | mls_id | integer |  | NO |  | int4
|  property | above_grade_finished_area | numeric |  | YES |  | numeric
|  property | above_grade_finished_area_source | character varying | 50 | YES |  | varchar
|  property | above_grade_finished_area_units | character varying | 25 | YES |  | varchar
|  property | above_grade_unfinished_area | numeric |  | YES |  | numeric
|  property | above_grade_unfinished_area_source | character varying | 50 | YES |  | varchar
|  property | above_grade_unfinished_area_units | character varying | 25 | YES |  | varchar
|  property | access_code | character varying | 25 | YES |  | varchar
|  property | accessibility_features | ARRAY |  | YES |  | _text
|  property | activation_date | date |  | YES |  | date
|  property | additional_parcels_description | character varying | 255 | YES |  | varchar
|  property | additional_parcels_yn | boolean |  | YES |  | bool
|  property | anchors_co_tenants | character varying | 1024 | YES |  | varchar
|  property | appliances | ARRAY |  | YES |  | _text
|  property | architectural_style | ARRAY |  | YES |  | _text
|  property | association_amenities | ARRAY |  | YES |  | _text
|  property | association_fee | numeric |  | YES |  | numeric
|  property | association_fee2 | numeric |  | YES |  | numeric
|  property | association_fee2_frequency | character varying | 25 | YES |  | varchar
|  property | association_fee_frequency | character varying | 25 | YES |  | varchar
|  property | association_fee_includes | ARRAY |  | YES |  | _text
|  property | association_name | character varying | 50 | YES |  | varchar
|  property | association_name2 | character varying | 50 | YES |  | varchar
|  property | association_phone | character varying | 16 | YES |  | varchar
|  property | association_phone2 | character varying | 16 | YES |  | varchar
|  property | association_yn | boolean |  | YES |  | bool
|  property | attached_garage_yn | boolean |  | YES |  | bool
|  property | attribution_contact | character varying | 80 | YES |  | varchar
|  property | availability_date | date |  | YES |  | date
|  property | available_lease_type | ARRAY |  | YES |  | _text
|  property | back_on_market_date | date |  | YES |  | date
|  property | basement | ARRAY |  | YES |  | _text
|  property | basement_yn | boolean |  | YES |  | bool
|  property | bathrooms_full | numeric |  | YES |  | numeric
|  property | bathrooms_half | numeric |  | YES |  | numeric
|  property | bathrooms_one_quarter | numeric |  | YES |  | numeric
|  property | bathrooms_partial | numeric |  | YES |  | numeric
|  property | bathrooms_three_quarter | numeric |  | YES |  | numeric
|  property | bathrooms_total_integer | numeric |  | YES |  | numeric
|  property | bedrooms_possible | numeric |  | YES |  | numeric
|  property | bedrooms_total | numeric |  | YES |  | numeric
|  property | below_grade_finished_area | numeric |  | YES |  | numeric
|  property | below_grade_finished_area_source | character varying | 50 | YES |  | varchar
|  property | below_grade_finished_area_units | character varying | 25 | YES |  | varchar
|  property | below_grade_unfinished_area | numeric |  | YES |  | numeric
|  property | below_grade_unfinished_area_source | character varying | 50 | YES |  | varchar
|  property | below_grade_unfinished_area_units | character varying | 25 | YES |  | varchar
|  property | body_type | ARRAY |  | YES |  | _text
|  property | builder_model | character varying | 50 | YES |  | varchar
|  property | builder_name | character varying | 50 | YES |  | varchar
|  property | building_area_source | character varying | 50 | YES |  | varchar
|  property | building_area_total | numeric |  | YES |  | numeric
|  property | building_area_units | character varying | 25 | YES |  | varchar
|  property | building_features | ARRAY |  | YES |  | _text
|  property | building_name | character varying | 50 | YES |  | varchar
|  property | business_name | character varying | 255 | YES |  | varchar
|  property | business_type | ARRAY |  | YES |  | _text
|  property | buyer_agent | bigint |  | YES |  | int8
|  property | buyer_agent_aor | character varying | 50 | YES |  | varchar
|  property | buyer_agent_designation | ARRAY |  | YES |  | _text
|  property | buyer_agent_direct_phone | character varying | 16 | YES |  | varchar
|  property | buyer_agent_email | character varying | 80 | YES |  | varchar
|  property | buyer_agent_fax | character varying | 16 | YES |  | varchar
|  property | buyer_agent_first_name | character varying | 50 | YES |  | varchar
|  property | buyer_agent_full_name | character varying | 150 | YES |  | varchar
|  property | buyer_agent_home_phone | character varying | 16 | YES |  | varchar
|  property | buyer_agent_key | character varying | 255 | YES |  | varchar
|  property | buyer_agent_last_name | character varying | 50 | YES |  | varchar
|  property | buyer_agent_middle_name | character varying | 50 | YES |  | varchar
|  property | buyer_agent_mls_id | character varying | 25 | YES |  | varchar
|  property | buyer_agent_mobile_phone | character varying | 16 | YES |  | varchar
|  property | buyer_agent_name_prefix | character varying | 10 | YES |  | varchar
|  property | buyer_agent_name_suffix | character varying | 10 | YES |  | varchar
|  property | buyer_agent_national_association_id | character varying | 25 | YES |  | varchar
|  property | buyer_agent_office_phone | character varying | 16 | YES |  | varchar
|  property | buyer_agent_office_phone_ext | character varying | 10 | YES |  | varchar
|  property | buyer_agent_pager | character varying | 16 | YES |  | varchar
|  property | buyer_agent_preferred_phone | character varying | 16 | YES |  | varchar
|  property | buyer_agent_preferred_phone_ext | character varying | 10 | YES |  | varchar
|  property | buyer_agent_state_license | character varying | 50 | YES |  | varchar
|  property | buyer_agent_toll_free_phone | character varying | 16 | YES |  | varchar
|  property | buyer_agent_url | character varying | 8000 | YES |  | varchar
|  property | buyer_agent_voice_mail | character varying | 16 | YES |  | varchar
|  property | buyer_agent_voice_mail_ext | character varying | 10 | YES |  | varchar
|  property | buyer_brokerage_compensation | character varying | 25 | YES |  | varchar
|  property | buyer_brokerage_compensation_type | character varying | 25 | YES |  | varchar
|  property | buyer_financing | ARRAY |  | YES |  | _text
|  property | buyer_office | bigint |  | YES |  | int8
|  property | buyer_office_aor | character varying | 50 | YES |  | varchar
|  property | buyer_office_email | character varying | 80 | YES |  | varchar
|  property | buyer_office_fax | character varying | 16 | YES |  | varchar
|  property | buyer_office_key | character varying | 255 | YES |  | varchar
|  property | buyer_office_mls_id | character varying | 25 | YES |  | varchar
|  property | buyer_office_name | character varying | 255 | YES |  | varchar
|  property | buyer_office_national_association_id | character varying | 25 | YES |  | varchar
|  property | buyer_office_phone | character varying | 16 | YES |  | varchar
|  property | buyer_office_phone_ext | character varying | 10 | YES |  | varchar
|  property | buyer_office_url | character varying | 8000 | YES |  | varchar
|  property | buyer_team | bigint |  | YES |  | int8
|  property | buyer_team_key | character varying | 255 | YES |  | varchar
|  property | buyer_team_name | character varying | 50 | YES |  | varchar
|  property | cable_tv_expense | numeric |  | YES |  | numeric
|  property | cancellation_date | date |  | YES |  | date
|  property | cap_rate | numeric |  | YES |  | numeric
|  property | carport_spaces | numeric |  | YES |  | numeric
|  property | carport_yn | boolean |  | YES |  | bool
|  property | carrier_route | character varying | 9 | YES |  | varchar
|  property | city | character varying | 50 | YES |  | varchar
|  property | city_region | character varying | 150 | YES |  | varchar
|  property | close_date | date |  | YES |  | date
|  property | close_price | numeric |  | YES |  | numeric
|  property | co_buyer_agent | bigint |  | YES |  | int8
|  property | co_buyer_agent_aor | character varying | 50 | YES |  | varchar
|  property | co_buyer_agent_designation | ARRAY |  | YES |  | _text
|  property | co_buyer_agent_direct_phone | character varying | 16 | YES |  | varchar
|  property | co_buyer_agent_email | character varying | 80 | YES |  | varchar
|  property | co_buyer_agent_fax | character varying | 16 | YES |  | varchar
|  property | co_buyer_agent_first_name | character varying | 50 | YES |  | varchar
|  property | co_buyer_agent_full_name | character varying | 150 | YES |  | varchar
|  property | co_buyer_agent_home_phone | character varying | 16 | YES |  | varchar
|  property | co_buyer_agent_key | character varying | 255 | YES |  | varchar
|  property | co_buyer_agent_last_name | character varying | 50 | YES |  | varchar
|  property | co_buyer_agent_middle_name | character varying | 50 | YES |  | varchar
|  property | co_buyer_agent_mls_id | character varying | 25 | YES |  | varchar
|  property | co_buyer_agent_mobile_phone | character varying | 16 | YES |  | varchar
|  property | co_buyer_agent_name_prefix | character varying | 10 | YES |  | varchar
|  property | co_buyer_agent_name_suffix | character varying | 10 | YES |  | varchar
|  property | co_buyer_agent_national_association_id | character varying | 25 | YES |  | varchar
|  property | co_buyer_agent_office_phone | character varying | 16 | YES |  | varchar
|  property | co_buyer_agent_office_phone_ext | character varying | 10 | YES |  | varchar
|  property | co_buyer_agent_pager | character varying | 16 | YES |  | varchar
|  property | co_buyer_agent_preferred_phone | character varying | 16 | YES |  | varchar
|  property | co_buyer_agent_preferred_phone_ext | character varying | 10 | YES |  | varchar
|  property | co_buyer_agent_state_license | character varying | 50 | YES |  | varchar
|  property | co_buyer_agent_toll_free_phone | character varying | 16 | YES |  | varchar
|  property | co_buyer_agent_url | character varying | 8000 | YES |  | varchar
|  property | co_buyer_agent_voice_mail | character varying | 16 | YES |  | varchar
|  property | co_buyer_agent_voice_mail_ext | character varying | 10 | YES |  | varchar
|  property | co_buyer_office | bigint |  | YES |  | int8
|  property | co_buyer_office_aor | character varying | 50 | YES |  | varchar
|  property | co_buyer_office_email | character varying | 80 | YES |  | varchar
|  property | co_buyer_office_fax | character varying | 16 | YES |  | varchar
|  property | co_buyer_office_key | character varying | 255 | YES |  | varchar
|  property | co_buyer_office_mls_id | character varying | 25 | YES |  | varchar
|  property | co_buyer_office_name | character varying | 255 | YES |  | varchar
|  property | co_buyer_office_national_association_id | character varying | 25 | YES |  | varchar
|  property | co_buyer_office_phone | character varying | 16 | YES |  | varchar
|  property | co_buyer_office_phone_ext | character varying | 10 | YES |  | varchar
|  property | co_buyer_office_url | character varying | 8000 | YES |  | varchar
|  property | co_list_agent | bigint |  | YES |  | int8
|  property | co_list_agent_aor | character varying | 50 | YES |  | varchar
|  property | co_list_agent_designation | ARRAY |  | YES |  | _text
|  property | co_list_agent_direct_phone | character varying | 16 | YES |  | varchar
|  property | co_list_agent_email | character varying | 80 | YES |  | varchar
|  property | co_list_agent_fax | character varying | 16 | YES |  | varchar
|  property | co_list_agent_first_name | character varying | 50 | YES |  | varchar
|  property | co_list_agent_full_name | character varying | 150 | YES |  | varchar
|  property | co_list_agent_home_phone | character varying | 16 | YES |  | varchar
|  property | co_list_agent_key | character varying | 255 | YES |  | varchar
|  property | co_list_agent_last_name | character varying | 50 | YES |  | varchar
|  property | co_list_agent_middle_name | character varying | 50 | YES |  | varchar
|  property | co_list_agent_mls_id | character varying | 25 | YES |  | varchar
|  property | co_list_agent_mobile_phone | character varying | 16 | YES |  | varchar
|  property | co_list_agent_name_prefix | character varying | 10 | YES |  | varchar
|  property | co_list_agent_name_suffix | character varying | 10 | YES |  | varchar
|  property | co_list_agent_national_association_id | character varying | 25 | YES |  | varchar
|  property | co_list_agent_office_phone | character varying | 16 | YES |  | varchar
|  property | co_list_agent_office_phone_ext | character varying | 10 | YES |  | varchar
|  property | co_list_agent_pager | character varying | 16 | YES |  | varchar
|  property | co_list_agent_preferred_phone | character varying | 16 | YES |  | varchar
|  property | co_list_agent_preferred_phone_ext | character varying | 10 | YES |  | varchar
|  property | co_list_agent_state_license | character varying | 50 | YES |  | varchar
|  property | co_list_agent_toll_free_phone | character varying | 16 | YES |  | varchar
|  property | co_list_agent_url | character varying | 8000 | YES |  | varchar
|  property | co_list_agent_voice_mail | character varying | 16 | YES |  | varchar
|  property | co_list_agent_voice_mail_ext | character varying | 10 | YES |  | varchar
|  property | co_list_office | bigint |  | YES |  | int8
|  property | co_list_office_aor | character varying | 50 | YES |  | varchar
|  property | co_list_office_email | character varying | 80 | YES |  | varchar
|  property | co_list_office_fax | character varying | 16 | YES |  | varchar
|  property | co_list_office_key | character varying | 255 | YES |  | varchar
|  property | co_list_office_mls_id | character varying | 25 | YES |  | varchar
|  property | co_list_office_name | character varying | 255 | YES |  | varchar
|  property | co_list_office_national_association_id | character varying | 25 | YES |  | varchar
|  property | co_list_office_phone | character varying | 16 | YES |  | varchar
|  property | co_list_office_phone_ext | character varying | 10 | YES |  | varchar
|  property | co_list_office_url | character varying | 8000 | YES |  | varchar
|  property | common_interest | character varying | 25 | YES |  | varchar
|  property | common_walls | ARRAY |  | YES |  | _text
|  property | community_features | ARRAY |  | YES |  | _text
|  property | compensation_comments | character varying | 255 | YES |  | varchar
|  property | comp_sale_yn | boolean |  | YES |  | bool
|  property | concessions | character varying | 25 | YES |  | varchar
|  property | concessions_amount | numeric |  | YES |  | numeric
|  property | concessions_comments | character varying | 200 | YES |  | varchar
|  property | construction_materials | ARRAY |  | YES |  | _text
|  property | continent_region | character varying | 150 | YES |  | varchar
|  property | contingency | character varying | 1024 | YES |  | varchar
|  property | contingent_date | date |  | YES |  | date
|  property | contract_status_change_date | date |  | YES |  | date
|  property | cooling | ARRAY |  | YES |  | _text
|  property | cooling_yn | boolean |  | YES |  | bool
|  property | copyright_notice | character varying | 500 | YES |  | varchar
|  property | country | character varying | 2 | YES |  | varchar
|  property | country_region | character varying | 150 | YES |  | varchar
|  property | county_or_parish | character varying | 50 | YES |  | varchar
|  property | covered_spaces | numeric |  | YES |  | numeric
|  property | crops_included_yn | boolean |  | YES |  | bool
|  property | cross_street | character varying | 50 | YES |  | varchar
|  property | cultivated_area | numeric |  | YES |  | numeric
|  property | cumulative_days_on_market | numeric |  | YES |  | numeric
|  property | current_financing | ARRAY |  | YES |  | _text
|  property | current_use | ARRAY |  | YES |  | _text
|  property | days_in_mls | numeric |  | YES |  | numeric
|  property | days_on_market | numeric |  | YES |  | numeric
|  property | days_on_site | numeric |  | YES |  | numeric
|  property | development_status | ARRAY |  | YES |  | _text
|  property | direction_faces | character varying | 25 | YES |  | varchar
|  property | directions | character varying | 1024 | YES |  | varchar
|  property | disclaimer | character varying | 500 | YES |  | varchar
|  property | disclosures | ARRAY |  | YES |  | _text
|  property | distance_to_bus_comments | character varying | 255 | YES |  | varchar
|  property | distance_to_bus_numeric | numeric |  | YES |  | numeric
|  property | distance_to_bus_units | character varying | 25 | YES |  | varchar
|  property | distance_to_electric_comments | character varying | 255 | YES |  | varchar
|  property | distance_to_electric_numeric | numeric |  | YES |  | numeric
|  property | distance_to_electric_units | character varying | 25 | YES |  | varchar
|  property | distance_to_freeway_comments | character varying | 255 | YES |  | varchar
|  property | distance_to_freeway_numeric | numeric |  | YES |  | numeric
|  property | distance_to_freeway_units | character varying | 25 | YES |  | varchar
|  property | distance_to_gas_comments | character varying | 255 | YES |  | varchar
|  property | distance_to_gas_numeric | numeric |  | YES |  | numeric
|  property | distance_to_gas_units | character varying | 25 | YES |  | varchar
|  property | distance_to_phone_service_comments | character varying | 255 | YES |  | varchar
|  property | distance_to_phone_service_numeric | numeric |  | YES |  | numeric
|  property | distance_to_phone_service_units | character varying | 25 | YES |  | varchar
|  property | distance_to_placeof_worship_comments | character varying | 255 | YES |  | varchar
|  property | distance_to_placeof_worship_numeric | numeric |  | YES |  | numeric
|  property | distance_to_placeof_worship_units | character varying | 25 | YES |  | varchar
|  property | distance_to_school_bus_comments | character varying | 255 | YES |  | varchar
|  property | distance_to_school_bus_numeric | numeric |  | YES |  | numeric
|  property | distance_to_school_bus_units | character varying | 25 | YES |  | varchar
|  property | distance_to_schools_comments | character varying | 255 | YES |  | varchar
|  property | distance_to_schools_numeric | numeric |  | YES |  | numeric
|  property | distance_to_schools_units | character varying | 25 | YES |  | varchar
|  property | distance_to_sewer_comments | character varying | 255 | YES |  | varchar
|  property | distance_to_sewer_numeric | numeric |  | YES |  | numeric
|  property | distance_to_sewer_units | character varying | 25 | YES |  | varchar
|  property | distance_to_shopping_comments | character varying | 255 | YES |  | varchar
|  property | distance_to_shopping_numeric | numeric |  | YES |  | numeric
|  property | distance_to_shopping_units | character varying | 25 | YES |  | varchar
|  property | distance_to_street_comments | character varying | 255 | YES |  | varchar
|  property | distance_to_street_numeric | numeric |  | YES |  | numeric
|  property | distance_to_street_units | character varying | 25 | YES |  | varchar
|  property | distance_to_water_comments | character varying | 255 | YES |  | varchar
|  property | distance_to_water_numeric | numeric |  | YES |  | numeric
|  property | distance_to_water_units | character varying | 25 | YES |  | varchar
|  property | documents_available | ARRAY |  | YES |  | _text
|  property | documents_change_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  property | documents_count | numeric |  | YES |  | numeric
|  property | doh1 | character varying | 25 | YES |  | varchar
|  property | doh2 | character varying | 25 | YES |  | varchar
|  property | doh3 | character varying | 25 | YES |  | varchar
|  property | door_features | ARRAY |  | YES |  | _text
|  property | dual_or_variable_rate_commission_yn | boolean |  | YES |  | bool
|  property | electric | ARRAY |  | YES |  | _text
|  property | electric_expense | numeric |  | YES |  | numeric
|  property | electric_on_property_yn | boolean |  | YES |  | bool
|  property | elementary_school | character varying | 50 | YES |  | varchar
|  property | elementary_school_district | character varying | 50 | YES |  | varchar
|  property | elevation | numeric |  | YES |  | numeric
|  property | elevation_units | character varying | 10 | YES |  | varchar
|  property | entry_level | numeric |  | YES |  | numeric
|  property | entry_location | character varying | 50 | YES |  | varchar
|  property | exclusions | character varying | 1024 | YES |  | varchar
|  property | existing_lease_type | ARRAY |  | YES |  | _text
|  property | expiration_date | date |  | YES |  | date
|  property | exterior_features | ARRAY |  | YES |  | _text
|  property | farm_credit_service_incl_yn | boolean |  | YES |  | bool
|  property | farm_land_area_source | character varying | 50 | YES |  | varchar
|  property | farm_land_area_units | character varying | 25 | YES |  | varchar
|  property | fencing | ARRAY |  | YES |  | _text
|  property | fha_eligibility | character varying | 25 | YES |  | varchar
|  property | financial_data_source | ARRAY |  | YES |  | _text
|  property | fireplace_features | ARRAY |  | YES |  | _text
|  property | fireplaces_total | numeric |  | YES |  | numeric
|  property | fireplace_yn | boolean |  | YES |  | bool
|  property | flooring | ARRAY |  | YES |  | _text
|  property | foundation_area | numeric |  | YES |  | numeric
|  property | foundation_details | ARRAY |  | YES |  | _text
|  property | frontage_length | character varying | 255 | YES |  | varchar
|  property | frontage_type | ARRAY |  | YES |  | _text
|  property | fuel_expense | numeric |  | YES |  | numeric
|  property | furnished | character varying | 50 | YES |  | varchar
|  property | furniture_replacement_expense | numeric |  | YES |  | numeric
|  property | garage_spaces | numeric |  | YES |  | numeric
|  property | garage_yn | boolean |  | YES |  | bool
|  property | gardener_expense | numeric |  | YES |  | numeric
|  property | grazing_permits_blm_yn | boolean |  | YES |  | bool
|  property | grazing_permits_forest_service_yn | boolean |  | YES |  | bool
|  property | grazing_permits_private_yn | boolean |  | YES |  | bool
|  property | green_building_verification | jsonb |  | YES |  | jsonb
|  property | green_building_verification_type | ARRAY |  | YES |  | _text
|  property | green_energy_efficient | ARRAY |  | YES |  | _text
|  property | green_energy_generation | ARRAY |  | YES |  | _text
|  property | green_indoor_air_quality | ARRAY |  | YES |  | _text
|  property | green_location | ARRAY |  | YES |  | _text
|  property | green_sustainability | ARRAY |  | YES |  | _text
|  property | green_verification_yn | boolean |  | YES |  | bool
|  property | green_water_conservation | ARRAY |  | YES |  | _text
|  property | gross_income | numeric |  | YES |  | numeric
|  property | gross_living_area_ansi | numeric |  | YES |  | numeric
|  property | gross_scheduled_income | numeric |  | YES |  | numeric
|  property | habitable_residence_yn | boolean |  | YES |  | bool
|  property | heating | ARRAY |  | YES |  | _text
|  property | heating_yn | boolean |  | YES |  | bool
|  property | high_school | character varying | 50 | YES |  | varchar
|  property | high_school_district | character varying | 50 | YES |  | varchar
|  property | history_transactional | jsonb |  | YES |  | jsonb
|  property | home_warranty_yn | boolean |  | YES |  | bool
|  property | horse_amenities | ARRAY |  | YES |  | _text
|  property | horse_yn | boolean |  | YES |  | bool
|  property | hours_days_of_operation | ARRAY |  | YES |  | _text
|  property | hours_days_of_operation_description | character varying | 255 | YES |  | varchar
|  property | inclusions | character varying | 1024 | YES |  | varchar
|  property | income_includes | ARRAY |  | YES |  | _text
|  property | insurance_expense | numeric |  | YES |  | numeric
|  property | interior_features | ARRAY |  | YES |  | _text
|  property | internet_address_display_yn | boolean |  | YES |  | bool
|  property | internet_automated_valuation_display_yn | boolean |  | YES |  | bool
|  property | internet_consumer_comment_yn | boolean |  | YES |  | bool
|  property | internet_entire_listing_display_yn | boolean |  | YES |  | bool
|  property | irrigation_source | ARRAY |  | YES |  | _text
|  property | irrigation_water_rights_acres | numeric |  | YES |  | numeric
|  property | irrigation_water_rights_yn | boolean |  | YES |  | bool
|  property | labor_information | ARRAY |  | YES |  | _text
|  property | land_lease_amount | numeric |  | YES |  | numeric
|  property | land_lease_amount_frequency | character varying | 25 | YES |  | varchar
|  property | land_lease_expiration_date | date |  | YES |  | date
|  property | land_lease_yn | boolean |  | YES |  | bool
|  property | latitude | numeric |  | YES |  | numeric
|  property | laundry_features | ARRAY |  | YES |  | _text
|  property | leasable_area | numeric |  | YES |  | numeric
|  property | leasable_area_units | character varying | 25 | YES |  | varchar
|  property | lease_amount | numeric |  | YES |  | numeric
|  property | lease_amount_frequency | character varying | 25 | YES |  | varchar
|  property | lease_assignable_yn | boolean |  | YES |  | bool
|  property | lease_considered_yn | boolean |  | YES |  | bool
|  property | lease_expiration | date |  | YES |  | date
|  property | lease_renewal_compensation | ARRAY |  | YES |  | _text
|  property | lease_renewal_option_yn | boolean |  | YES |  | bool
|  property | lease_term | character varying | 25 | YES |  | varchar
|  property | levels | ARRAY |  | YES |  | _text
|  property | license1 | character varying | 25 | YES |  | varchar
|  property | license2 | character varying | 25 | YES |  | varchar
|  property | license3 | character varying | 25 | YES |  | varchar
|  property | licenses_expense | numeric |  | YES |  | numeric
|  property | list_agent | bigint |  | YES |  | int8
|  property | list_agent_aor | character varying | 50 | YES |  | varchar
|  property | list_agent_designation | ARRAY |  | YES |  | _text
|  property | list_agent_direct_phone | character varying | 16 | YES |  | varchar
|  property | list_agent_email | character varying | 80 | YES |  | varchar
|  property | list_agent_fax | character varying | 16 | YES |  | varchar
|  property | list_agent_first_name | character varying | 50 | YES |  | varchar
|  property | list_agent_full_name | character varying | 150 | YES |  | varchar
|  property | list_agent_home_phone | character varying | 16 | YES |  | varchar
|  property | list_agent_key | character varying | 255 | YES |  | varchar
|  property | list_agent_last_name | character varying | 50 | YES |  | varchar
|  property | list_agent_middle_name | character varying | 50 | YES |  | varchar
|  property | list_agent_mls_id | character varying | 25 | YES |  | varchar
|  property | list_agent_mobile_phone | character varying | 16 | YES |  | varchar
|  property | list_agent_name_prefix | character varying | 10 | YES |  | varchar
|  property | list_agent_name_suffix | character varying | 10 | YES |  | varchar
|  property | list_agent_national_association_id | character varying | 25 | YES |  | varchar
|  property | list_agent_office_phone | character varying | 16 | YES |  | varchar
|  property | list_agent_office_phone_ext | character varying | 10 | YES |  | varchar
|  property | list_agent_pager | character varying | 16 | YES |  | varchar
|  property | list_agent_preferred_phone | character varying | 16 | YES |  | varchar
|  property | list_agent_preferred_phone_ext | character varying | 10 | YES |  | varchar
|  property | list_agent_state_license | character varying | 50 | YES |  | varchar
|  property | list_agent_toll_free_phone | character varying | 16 | YES |  | varchar
|  property | list_agent_url | character varying | 8000 | YES |  | varchar
|  property | list_agent_voice_mail | character varying | 16 | YES |  | varchar
|  property | list_agent_voice_mail_ext | character varying | 10 | YES |  | varchar
|  property | list_aor | character varying | 50 | YES |  | varchar
|  property | listing_agreement | character varying | 50 | YES |  | varchar
|  property | listing_contract_date | date |  | YES |  | date
|  property | listing_id | character varying | 255 | YES |  | varchar
|  property | listing_key | character varying | 255 | YES |  | varchar
|  property | listing_service | character varying | 25 | YES |  | varchar
|  property | listing_terms | ARRAY |  | YES |  | _text
|  property | listing_url | character varying | 8000 | YES |  | varchar
|  property | listing_url_description | character varying | 30 | YES |  | varchar
|  property | list_office | bigint |  | YES |  | int8
|  property | list_office_aor | character varying | 50 | YES |  | varchar
|  property | list_office_email | character varying | 80 | YES |  | varchar
|  property | list_office_fax | character varying | 16 | YES |  | varchar
|  property | list_office_key | character varying | 255 | YES |  | varchar
|  property | list_office_mls_id | character varying | 25 | YES |  | varchar
|  property | list_office_name | character varying | 255 | YES |  | varchar
|  property | list_office_national_association_id | character varying | 25 | YES |  | varchar
|  property | list_office_phone | character varying | 16 | YES |  | varchar
|  property | list_office_phone_ext | character varying | 10 | YES |  | varchar
|  property | list_office_url | character varying | 8000 | YES |  | varchar
|  property | list_price | numeric |  | YES |  | numeric
|  property | list_price_low | numeric |  | YES |  | numeric
|  property | list_team | bigint |  | YES |  | int8
|  property | list_team_key | character varying | 255 | YES |  | varchar
|  property | list_team_name | character varying | 50 | YES |  | varchar
|  property | living_area | numeric |  | YES |  | numeric
|  property | living_area_source | character varying | 50 | YES |  | varchar
|  property | living_area_units | character varying | 25 | YES |  | varchar
|  property | lock_box_location | character varying | 255 | YES |  | varchar
|  property | lock_box_serial_number | character varying | 25 | YES |  | varchar
|  property | lock_box_type | ARRAY |  | YES |  | _text
|  property | longitude | numeric |  | YES |  | numeric
|  property | lot_dimensions_source | character varying | 50 | YES |  | varchar
|  property | lot_features | ARRAY |  | YES |  | _text
|  property | lot_size_acres | numeric |  | YES |  | numeric
|  property | lot_size_area | numeric |  | YES |  | numeric
|  property | lot_size_dimensions | character varying | 150 | YES |  | varchar
|  property | lot_size_source | character varying | 50 | YES |  | varchar
|  property | lot_size_square_feet | numeric |  | YES |  | numeric
|  property | lot_size_units | character varying | 25 | YES |  | varchar
|  property | main_level_bathrooms | numeric |  | YES |  | numeric
|  property | main_level_bedrooms | numeric |  | YES |  | numeric
|  property | maintenance_expense | numeric |  | YES |  | numeric
|  property | major_change_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  property | major_change_type | character varying | 255 | YES |  | varchar
|  property | make | character varying | 50 | YES |  | varchar
|  property | manager_expense | numeric |  | YES |  | numeric
|  property | map_coordinate | character varying | 25 | YES |  | varchar
|  property | map_coordinate_source | character varying | 25 | YES |  | varchar
|  property | map_url | character varying | 8000 | YES |  | varchar
|  property | media | jsonb |  | YES |  | jsonb
|  property | middle_or_junior_school | character varying | 50 | YES |  | varchar
|  property | middle_or_junior_school_district | character varying | 50 | YES |  | varchar
|  property | mls_area_major | character varying | 50 | YES |  | varchar
|  property | mls_area_minor | character varying | 50 | YES |  | varchar
|  property | mls_status | character varying | 50 | YES |  | varchar
|  property | mobile_dim_units | character varying | 25 | YES |  | varchar
|  property | mobile_home_remains_yn | boolean |  | YES |  | bool
|  property | mobile_length | numeric |  | YES |  | numeric
|  property | mobile_width | numeric |  | YES |  | numeric
|  property | model | character varying | 50 | YES |  | varchar
|  property | modification_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  property | net_operating_income | numeric |  | YES |  | numeric
|  property | new_construction_yn | boolean |  | YES |  | bool
|  property | new_taxes_expense | numeric |  | YES |  | numeric
|  property | number_of_buildings | numeric |  | YES |  | numeric
|  property | number_of_full_time_employees | numeric |  | YES |  | numeric
|  property | number_of_lots | numeric |  | YES |  | numeric
|  property | number_of_pads | numeric |  | YES |  | numeric
|  property | number_of_part_time_employees | numeric |  | YES |  | numeric
|  property | number_of_separate_electric_meters | numeric |  | YES |  | numeric
|  property | number_of_separate_gas_meters | numeric |  | YES |  | numeric
|  property | number_of_separate_water_meters | numeric |  | YES |  | numeric
|  property | number_of_units_in_community | numeric |  | YES |  | numeric
|  property | number_of_units_leased | numeric |  | YES |  | numeric
|  property | number_of_units_mo_mo | numeric |  | YES |  | numeric
|  property | number_of_units_total | numeric |  | YES |  | numeric
|  property | number_of_units_vacant | numeric |  | YES |  | numeric
|  property | occupant_name | character varying | 50 | YES |  | varchar
|  property | occupant_phone | character varying | 16 | YES |  | varchar
|  property | occupant_type | character varying | 50 | YES |  | varchar
|  property | off_market_date | date |  | YES |  | date
|  property | off_market_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  property | on_market_date | date |  | YES |  | date
|  property | on_market_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  property | open_house | jsonb |  | YES |  | jsonb
|  property | open_house_modification_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  property | open_parking_spaces | numeric |  | YES |  | numeric
|  property | open_parking_yn | boolean |  | YES |  | bool
|  property | operating_expense | numeric |  | YES |  | numeric
|  property | operating_expense_includes | ARRAY |  | YES |  | _text
|  property | original_entry_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  property | original_list_price | numeric |  | YES |  | numeric
|  property | originating_system | bigint |  | YES |  | int8
|  property | originating_system_id | character varying | 25 | YES |  | varchar
|  property | originating_system_key | character varying | 255 | YES |  | varchar
|  property | originating_system_name | character varying | 255 | YES |  | varchar
|  property | other_equipment | ARRAY |  | YES |  | _text
|  property | other_expense | numeric |  | YES |  | numeric
|  property | other_parking | character varying | 1024 | YES |  | varchar
|  property | other_structures | ARRAY |  | YES |  | _text
|  property | owner_name | character varying | 50 | YES |  | varchar
|  property | owner_pays | ARRAY |  | YES |  | _text
|  property | owner_phone | character varying | 16 | YES |  | varchar
|  property | ownership | character varying | 1024 | YES |  | varchar
|  property | ownership_type | character varying | 50 | YES |  | varchar
|  property | parcel_number | character varying | 50 | YES |  | varchar
|  property | parking_features | ARRAY |  | YES |  | _text
|  property | parking_total | numeric |  | YES |  | numeric
|  property | park_manager_name | character varying | 50 | YES |  | varchar
|  property | park_manager_phone | character varying | 16 | YES |  | varchar
|  property | park_name | character varying | 50 | YES |  | varchar
|  property | pasture_area | numeric |  | YES |  | numeric
|  property | patio_and_porch_features | ARRAY |  | YES |  | _text
|  property | pending_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  property | pest_control_expense | numeric |  | YES |  | numeric
|  property | pets_allowed | ARRAY |  | YES |  | _text
|  property | photos_change_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  property | photos_count | numeric |  | YES |  | numeric
|  property | pool_expense | numeric |  | YES |  | numeric
|  property | pool_features | ARRAY |  | YES |  | _text
|  property | pool_private_yn | boolean |  | YES |  | bool
|  property | possession | ARRAY |  | YES |  | _text
|  property | possible_use | ARRAY |  | YES |  | _text
|  property | postal_city | character varying | 50 | YES |  | varchar
|  property | postal_code | character varying | 10 | YES |  | varchar
|  property | postal_code_plus4 | character varying | 4 | YES |  | varchar
|  property | power_production | jsonb |  | YES |  | jsonb
|  property | power_production_type | ARRAY |  | YES |  | _text
|  property | power_production_yn | boolean |  | YES |  | bool
|  property | previous_list_price | numeric |  | YES |  | numeric
|  property | price_change_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  property | private_office_remarks | character varying | 4000 | YES |  | varchar
|  property | private_remarks | character varying | 4000 | YES |  | varchar
|  property | professional_management_expense | numeric |  | YES |  | numeric
|  property | property_attached_yn | boolean |  | YES |  | bool
|  property | property_condition | ARRAY |  | YES |  | _text
|  property | property_sub_type | character varying | 50 | YES |  | varchar
|  property | property_time_zone_name | character varying | 150 | YES |  | varchar
|  property | property_time_zone_observes_dst_yn | boolean |  | YES |  | bool
|  property | property_time_zone_standard_offset | numeric |  | YES |  | numeric
|  property | property_type | character varying | 50 | YES |  | varchar
|  property | public_remarks | character varying | 4000 | YES |  | varchar
|  property | public_survey_range | character varying | 20 | YES |  | varchar
|  property | public_survey_section | character varying | 20 | YES |  | varchar
|  property | public_survey_township | character varying | 20 | YES |  | varchar
|  property | purchase_contract_date | date |  | YES |  | date
|  property | range_area | numeric |  | YES |  | numeric
|  property | rent_control_yn | boolean |  | YES |  | bool
|  property | rent_includes | ARRAY |  | YES |  | _text
|  property | road_frontage_type | ARRAY |  | YES |  | _text
|  property | road_responsibility | ARRAY |  | YES |  | _text
|  property | road_surface_type | ARRAY |  | YES |  | _text
|  property | roof | ARRAY |  | YES |  | _text
|  property | rooms | jsonb |  | YES |  | jsonb
|  property | rooms_total | numeric |  | YES |  | numeric
|  property | room_type | ARRAY |  | YES |  | _text
|  property | rv_parking_dimensions | character varying | 50 | YES |  | varchar
|  property | seating_capacity | numeric |  | YES |  | numeric
|  property | security_features | ARRAY |  | YES |  | _text
|  property | senior_community_yn | boolean |  | YES |  | bool
|  property | serial_u | character varying | 25 | YES |  | varchar
|  property | serial_x | character varying | 25 | YES |  | varchar
|  property | serial_xx | character varying | 25 | YES |  | varchar
|  property | sewer | ARRAY |  | YES |  | _text
|  property | showing_advance_notice | numeric |  | YES |  | numeric
|  property | showing_attended_yn | boolean |  | YES |  | bool
|  property | showing_considerations | ARRAY |  | YES |  | _text
|  property | showing_contact_name | character varying | 40 | YES |  | varchar
|  property | showing_contact_phone | character varying | 16 | YES |  | varchar
|  property | showing_contact_phone_ext | character varying | 10 | YES |  | varchar
|  property | showing_contact_type | ARRAY |  | YES |  | _text
|  property | showing_days | ARRAY |  | YES |  | _text
|  property | showing_end_time | timestamp with time zone |  | YES |  | timestamptz
|  property | showing_instructions | character varying | 4000 | YES |  | varchar
|  property | showing_requirements | ARRAY |  | YES |  | _text
|  property | showing_service_name | character varying | 50 | YES |  | varchar
|  property | showing_start_time | timestamp with time zone |  | YES |  | timestamptz
|  property | sign_on_property_yn | boolean |  | YES |  | bool
|  property | simple_days_on_market | numeric |  | YES |  | numeric
|  property | skirt | ARRAY |  | YES |  | _text
|  property | social_media | jsonb |  | YES |  | jsonb
|  property | source_system | bigint |  | YES |  | int8
|  property | source_system_id | character varying | 25 | YES |  | varchar
|  property | source_system_key | character varying | 255 | YES |  | varchar
|  property | source_system_name | character varying | 255 | YES |  | varchar
|  property | spa_features | ARRAY |  | YES |  | _text
|  property | spa_yn | boolean |  | YES |  | bool
|  property | special_licenses | ARRAY |  | YES |  | _text
|  property | special_listing_conditions | ARRAY |  | YES |  | _text
|  property | standard_status | character varying | 25 | YES |  | varchar
|  property | start_showing_date | date |  | YES |  | date
|  property | state_or_province | character varying | 2 | YES |  | varchar
|  property | state_region | character varying | 150 | YES |  | varchar
|  property | status_change_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  property | stories | numeric |  | YES |  | numeric
|  property | stories_total | numeric |  | YES |  | numeric
|  property | street_additional_info | character varying | 50 | YES |  | varchar
|  property | street_dir_prefix | character varying | 15 | YES |  | varchar
|  property | street_dir_suffix | character varying | 15 | YES |  | varchar
|  property | street_name | character varying | 50 | YES |  | varchar
|  property | street_number | character varying | 25 | YES |  | varchar
|  property | street_number_numeric | numeric |  | YES |  | numeric
|  property | street_suffix | character varying | 25 | YES |  | varchar
|  property | street_suffix_modifier | character varying | 25 | YES |  | varchar
|  property | structure_type | ARRAY |  | YES |  | _text
|  property | sub_agency_compensation | character varying | 25 | YES |  | varchar
|  property | sub_agency_compensation_type | character varying | 25 | YES |  | varchar
|  property | subdivision_name | character varying | 50 | YES |  | varchar
|  property | supplies_expense | numeric |  | YES |  | numeric
|  property | syndicate_to | ARRAY |  | YES |  | _text
|  property | syndication_remarks | character varying | 4000 | YES |  | varchar
|  property | tax_annual_amount | numeric |  | YES |  | numeric
|  property | tax_annual_amount_per_living_area_unit | numeric |  | YES |  | numeric
|  property | tax_annual_amount_per_square_foot | numeric |  | YES |  | numeric
|  property | tax_assessed_value | numeric |  | YES |  | numeric
|  property | tax_block | character varying | 25 | YES |  | varchar
|  property | tax_book_number | character varying | 25 | YES |  | varchar
|  property | tax_legal_description | character varying | 6000 | YES |  | varchar
|  property | tax_lot | character varying | 25 | YES |  | varchar
|  property | tax_map_number | character varying | 25 | YES |  | varchar
|  property | tax_other_annual_assessment_amount | numeric |  | YES |  | numeric
|  property | tax_parcel_letter | character varying | 25 | YES |  | varchar
|  property | tax_status_current | ARRAY |  | YES |  | _text
|  property | tax_tract | character varying | 25 | YES |  | varchar
|  property | tax_year | numeric |  | YES |  | numeric
|  property | tenant_pays | ARRAY |  | YES |  | _text
|  property | topography | character varying | 255 | YES |  | varchar
|  property | total_actual_rent | numeric |  | YES |  | numeric
|  property | township | character varying | 50 | YES |  | varchar
|  property | transaction_broker_compensation | character varying | 25 | YES |  | varchar
|  property | transaction_broker_compensation_type | character varying | 25 | YES |  | varchar
|  property | trash_expense | numeric |  | YES |  | numeric
|  property | unit_number | character varying | 25 | YES |  | varchar
|  property | units_furnished | character varying | 25 | YES |  | varchar
|  property | unit_types | jsonb |  | YES |  | jsonb
|  property | unit_type_type | ARRAY |  | YES |  | _text
|  property | universal_property_id | character varying | 128 | YES |  | varchar
|  property | universal_property_sub_id | character varying | 128 | YES |  | varchar
|  property | unparsed_address | character varying | 255 | YES |  | varchar
|  property | utilities | ARRAY |  | YES |  | _text
|  property | vacancy_allowance | numeric |  | YES |  | numeric
|  property | vacancy_allowance_rate | numeric |  | YES |  | numeric
|  property | vegetation | ARRAY |  | YES |  | _text
|  property | videos_change_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  property | videos_count | numeric |  | YES |  | numeric
|  property | view | ARRAY |  | YES |  | _text
|  property | view_yn | boolean |  | YES |  | bool
|  property | virtual_tour_url_branded | character varying | 8000 | YES |  | varchar
|  property | virtual_tour_url_unbranded | character varying | 8000 | YES |  | varchar
|  property | walk_score | numeric |  | YES |  | numeric
|  property | water_body_name | character varying | 50 | YES |  | varchar
|  property | waterfront_features | ARRAY |  | YES |  | _text
|  property | waterfront_yn | boolean |  | YES |  | bool
|  property | water_sewer_expense | numeric |  | YES |  | numeric
|  property | water_source | ARRAY |  | YES |  | _text
|  property | window_features | ARRAY |  | YES |  | _text
|  property | withdrawn_date | date |  | YES |  | date
|  property | wooded_area | numeric |  | YES |  | numeric
|  property | workmans_compensation_expense | numeric |  | YES |  | numeric
|  property | year_built | numeric |  | YES |  | numeric
|  property | year_built_details | character varying | 1024 | YES |  | varchar
|  property | year_built_effective | numeric |  | YES |  | numeric
|  property | year_built_source | character varying | 60 | YES |  | varchar
|  property | year_established | numeric |  | YES |  | numeric
|  property | years_current_owner | numeric |  | YES |  | numeric
|  property | zoning | character varying | 25 | YES |  | varchar
|  property | zoning_description | character varying | 255 | YES |  | varchar
|  property | description_embedding | USER-DEFINED |  | YES |  | vector
|  property | created_at | timestamp with time zone |  | YES | now() | timestamptz
|  property | updated_at | timestamp with time zone |  | YES | now() | timestamptz
|  property_actris | id | bigint |  | NO | nextval('property_id_seq'::regclass) | int8
|  property_actris | mls_id | integer |  | NO |  | int4
|  property_actris | above_grade_finished_area | numeric |  | YES |  | numeric
|  property_actris | above_grade_finished_area_source | character varying | 50 | YES |  | varchar
|  property_actris | above_grade_finished_area_units | character varying | 25 | YES |  | varchar
|  property_actris | above_grade_unfinished_area | numeric |  | YES |  | numeric
|  property_actris | above_grade_unfinished_area_source | character varying | 50 | YES |  | varchar
|  property_actris | above_grade_unfinished_area_units | character varying | 25 | YES |  | varchar
|  property_actris | access_code | character varying | 25 | YES |  | varchar
|  property_actris | accessibility_features | ARRAY |  | YES |  | _text
|  property_actris | activation_date | date |  | YES |  | date
|  property_actris | additional_parcels_description | character varying | 255 | YES |  | varchar
|  property_actris | additional_parcels_yn | boolean |  | YES |  | bool
|  property_actris | anchors_co_tenants | character varying | 1024 | YES |  | varchar
|  property_actris | appliances | ARRAY |  | YES |  | _text
|  property_actris | architectural_style | ARRAY |  | YES |  | _text
|  property_actris | association_amenities | ARRAY |  | YES |  | _text
|  property_actris | association_fee | numeric |  | YES |  | numeric
|  property_actris | association_fee2 | numeric |  | YES |  | numeric
|  property_actris | association_fee2_frequency | character varying | 25 | YES |  | varchar
|  property_actris | association_fee_frequency | character varying | 25 | YES |  | varchar
|  property_actris | association_fee_includes | ARRAY |  | YES |  | _text
|  property_actris | association_name | character varying | 50 | YES |  | varchar
|  property_actris | association_name2 | character varying | 50 | YES |  | varchar
|  property_actris | association_phone | character varying | 16 | YES |  | varchar
|  property_actris | association_phone2 | character varying | 16 | YES |  | varchar
|  property_actris | association_yn | boolean |  | YES |  | bool
|  property_actris | attached_garage_yn | boolean |  | YES |  | bool
|  property_actris | attribution_contact | character varying | 80 | YES |  | varchar
|  property_actris | availability_date | date |  | YES |  | date
|  property_actris | available_lease_type | ARRAY |  | YES |  | _text
|  property_actris | back_on_market_date | date |  | YES |  | date
|  property_actris | basement | ARRAY |  | YES |  | _text
|  property_actris | basement_yn | boolean |  | YES |  | bool
|  property_actris | bathrooms_full | numeric |  | YES |  | numeric
|  property_actris | bathrooms_half | numeric |  | YES |  | numeric
|  property_actris | bathrooms_one_quarter | numeric |  | YES |  | numeric
|  property_actris | bathrooms_partial | numeric |  | YES |  | numeric
|  property_actris | bathrooms_three_quarter | numeric |  | YES |  | numeric
|  property_actris | bathrooms_total_integer | numeric |  | YES |  | numeric
|  property_actris | bedrooms_possible | numeric |  | YES |  | numeric
|  property_actris | bedrooms_total | numeric |  | YES |  | numeric
|  property_actris | below_grade_finished_area | numeric |  | YES |  | numeric
|  property_actris | below_grade_finished_area_source | character varying | 50 | YES |  | varchar
|  property_actris | below_grade_finished_area_units | character varying | 25 | YES |  | varchar
|  property_actris | below_grade_unfinished_area | numeric |  | YES |  | numeric
|  property_actris | below_grade_unfinished_area_source | character varying | 50 | YES |  | varchar
|  property_actris | below_grade_unfinished_area_units | character varying | 25 | YES |  | varchar
|  property_actris | body_type | ARRAY |  | YES |  | _text
|  property_actris | builder_model | character varying | 50 | YES |  | varchar
|  property_actris | builder_name | character varying | 50 | YES |  | varchar
|  property_actris | building_area_source | character varying | 50 | YES |  | varchar
|  property_actris | building_area_total | numeric |  | YES |  | numeric
|  property_actris | building_area_units | character varying | 25 | YES |  | varchar
|  property_actris | building_features | ARRAY |  | YES |  | _text
|  property_actris | building_name | character varying | 50 | YES |  | varchar
|  property_actris | business_name | character varying | 255 | YES |  | varchar
|  property_actris | business_type | ARRAY |  | YES |  | _text
|  property_actris | buyer_agent | bigint |  | YES |  | int8
|  property_actris | buyer_agent_aor | character varying | 50 | YES |  | varchar
|  property_actris | buyer_agent_designation | ARRAY |  | YES |  | _text
|  property_actris | buyer_agent_direct_phone | character varying | 16 | YES |  | varchar
|  property_actris | buyer_agent_email | character varying | 80 | YES |  | varchar
|  property_actris | buyer_agent_fax | character varying | 16 | YES |  | varchar
|  property_actris | buyer_agent_first_name | character varying | 50 | YES |  | varchar
|  property_actris | buyer_agent_full_name | character varying | 150 | YES |  | varchar
|  property_actris | buyer_agent_home_phone | character varying | 16 | YES |  | varchar
|  property_actris | buyer_agent_key | character varying | 255 | YES |  | varchar
|  property_actris | buyer_agent_last_name | character varying | 50 | YES |  | varchar
|  property_actris | buyer_agent_middle_name | character varying | 50 | YES |  | varchar
|  property_actris | buyer_agent_mls_id | character varying | 25 | YES |  | varchar
|  property_actris | buyer_agent_mobile_phone | character varying | 16 | YES |  | varchar
|  property_actris | buyer_agent_name_prefix | character varying | 10 | YES |  | varchar
|  property_actris | buyer_agent_name_suffix | character varying | 10 | YES |  | varchar
|  property_actris | buyer_agent_national_association_id | character varying | 25 | YES |  | varchar
|  property_actris | buyer_agent_office_phone | character varying | 16 | YES |  | varchar
|  property_actris | buyer_agent_office_phone_ext | character varying | 10 | YES |  | varchar
|  property_actris | buyer_agent_pager | character varying | 16 | YES |  | varchar
|  property_actris | buyer_agent_preferred_phone | character varying | 16 | YES |  | varchar
|  property_actris | buyer_agent_preferred_phone_ext | character varying | 10 | YES |  | varchar
|  property_actris | buyer_agent_state_license | character varying | 50 | YES |  | varchar
|  property_actris | buyer_agent_toll_free_phone | character varying | 16 | YES |  | varchar
|  property_actris | buyer_agent_url | character varying | 8000 | YES |  | varchar
|  property_actris | buyer_agent_voice_mail | character varying | 16 | YES |  | varchar
|  property_actris | buyer_agent_voice_mail_ext | character varying | 10 | YES |  | varchar
|  property_actris | buyer_brokerage_compensation | character varying | 25 | YES |  | varchar
|  property_actris | buyer_brokerage_compensation_type | character varying | 25 | YES |  | varchar
|  property_actris | buyer_financing | ARRAY |  | YES |  | _text
|  property_actris | buyer_office | bigint |  | YES |  | int8
|  property_actris | buyer_office_aor | character varying | 50 | YES |  | varchar
|  property_actris | buyer_office_email | character varying | 80 | YES |  | varchar
|  property_actris | buyer_office_fax | character varying | 16 | YES |  | varchar
|  property_actris | buyer_office_key | character varying | 255 | YES |  | varchar
|  property_actris | buyer_office_mls_id | character varying | 25 | YES |  | varchar
|  property_actris | buyer_office_name | character varying | 255 | YES |  | varchar
|  property_actris | buyer_office_national_association_id | character varying | 25 | YES |  | varchar
|  property_actris | buyer_office_phone | character varying | 16 | YES |  | varchar
|  property_actris | buyer_office_phone_ext | character varying | 10 | YES |  | varchar
|  property_actris | buyer_office_url | character varying | 8000 | YES |  | varchar
|  property_actris | buyer_team | bigint |  | YES |  | int8
|  property_actris | buyer_team_key | character varying | 255 | YES |  | varchar
|  property_actris | buyer_team_name | character varying | 50 | YES |  | varchar
|  property_actris | cable_tv_expense | numeric |  | YES |  | numeric
|  property_actris | cancellation_date | date |  | YES |  | date
|  property_actris | cap_rate | numeric |  | YES |  | numeric
|  property_actris | carport_spaces | numeric |  | YES |  | numeric
|  property_actris | carport_yn | boolean |  | YES |  | bool
|  property_actris | carrier_route | character varying | 9 | YES |  | varchar
|  property_actris | city | character varying | 50 | YES |  | varchar
|  property_actris | city_region | character varying | 150 | YES |  | varchar
|  property_actris | close_date | date |  | YES |  | date
|  property_actris | close_price | numeric |  | YES |  | numeric
|  property_actris | co_buyer_agent | bigint |  | YES |  | int8
|  property_actris | co_buyer_agent_aor | character varying | 50 | YES |  | varchar
|  property_actris | co_buyer_agent_designation | ARRAY |  | YES |  | _text
|  property_actris | co_buyer_agent_direct_phone | character varying | 16 | YES |  | varchar
|  property_actris | co_buyer_agent_email | character varying | 80 | YES |  | varchar
|  property_actris | co_buyer_agent_fax | character varying | 16 | YES |  | varchar
|  property_actris | co_buyer_agent_first_name | character varying | 50 | YES |  | varchar
|  property_actris | co_buyer_agent_full_name | character varying | 150 | YES |  | varchar
|  property_actris | co_buyer_agent_home_phone | character varying | 16 | YES |  | varchar
|  property_actris | co_buyer_agent_key | character varying | 255 | YES |  | varchar
|  property_actris | co_buyer_agent_last_name | character varying | 50 | YES |  | varchar
|  property_actris | co_buyer_agent_middle_name | character varying | 50 | YES |  | varchar
|  property_actris | co_buyer_agent_mls_id | character varying | 25 | YES |  | varchar
|  property_actris | co_buyer_agent_mobile_phone | character varying | 16 | YES |  | varchar
|  property_actris | co_buyer_agent_name_prefix | character varying | 10 | YES |  | varchar
|  property_actris | co_buyer_agent_name_suffix | character varying | 10 | YES |  | varchar
|  property_actris | co_buyer_agent_national_association_id | character varying | 25 | YES |  | varchar
|  property_actris | co_buyer_agent_office_phone | character varying | 16 | YES |  | varchar
|  property_actris | co_buyer_agent_office_phone_ext | character varying | 10 | YES |  | varchar
|  property_actris | co_buyer_agent_pager | character varying | 16 | YES |  | varchar
|  property_actris | co_buyer_agent_preferred_phone | character varying | 16 | YES |  | varchar
|  property_actris | co_buyer_agent_preferred_phone_ext | character varying | 10 | YES |  | varchar
|  property_actris | co_buyer_agent_state_license | character varying | 50 | YES |  | varchar
|  property_actris | co_buyer_agent_toll_free_phone | character varying | 16 | YES |  | varchar
|  property_actris | co_buyer_agent_url | character varying | 8000 | YES |  | varchar
|  property_actris | co_buyer_agent_voice_mail | character varying | 16 | YES |  | varchar
|  property_actris | co_buyer_agent_voice_mail_ext | character varying | 10 | YES |  | varchar
|  property_actris | co_buyer_office | bigint |  | YES |  | int8
|  property_actris | co_buyer_office_aor | character varying | 50 | YES |  | varchar
|  property_actris | co_buyer_office_email | character varying | 80 | YES |  | varchar
|  property_actris | co_buyer_office_fax | character varying | 16 | YES |  | varchar
|  property_actris | co_buyer_office_key | character varying | 255 | YES |  | varchar
|  property_actris | co_buyer_office_mls_id | character varying | 25 | YES |  | varchar
|  property_actris | co_buyer_office_name | character varying | 255 | YES |  | varchar
|  property_actris | co_buyer_office_national_association_id | character varying | 25 | YES |  | varchar
|  property_actris | co_buyer_office_phone | character varying | 16 | YES |  | varchar
|  property_actris | co_buyer_office_phone_ext | character varying | 10 | YES |  | varchar
|  property_actris | co_buyer_office_url | character varying | 8000 | YES |  | varchar
|  property_actris | co_list_agent | bigint |  | YES |  | int8
|  property_actris | co_list_agent_aor | character varying | 50 | YES |  | varchar
|  property_actris | co_list_agent_designation | ARRAY |  | YES |  | _text
|  property_actris | co_list_agent_direct_phone | character varying | 16 | YES |  | varchar
|  property_actris | co_list_agent_email | character varying | 80 | YES |  | varchar
|  property_actris | co_list_agent_fax | character varying | 16 | YES |  | varchar
|  property_actris | co_list_agent_first_name | character varying | 50 | YES |  | varchar
|  property_actris | co_list_agent_full_name | character varying | 150 | YES |  | varchar
|  property_actris | co_list_agent_home_phone | character varying | 16 | YES |  | varchar
|  property_actris | co_list_agent_key | character varying | 255 | YES |  | varchar
|  property_actris | co_list_agent_last_name | character varying | 50 | YES |  | varchar
|  property_actris | co_list_agent_middle_name | character varying | 50 | YES |  | varchar
|  property_actris | co_list_agent_mls_id | character varying | 25 | YES |  | varchar
|  property_actris | co_list_agent_mobile_phone | character varying | 16 | YES |  | varchar
|  property_actris | co_list_agent_name_prefix | character varying | 10 | YES |  | varchar
|  property_actris | co_list_agent_name_suffix | character varying | 10 | YES |  | varchar
|  property_actris | co_list_agent_national_association_id | character varying | 25 | YES |  | varchar
|  property_actris | co_list_agent_office_phone | character varying | 16 | YES |  | varchar
|  property_actris | co_list_agent_office_phone_ext | character varying | 10 | YES |  | varchar
|  property_actris | co_list_agent_pager | character varying | 16 | YES |  | varchar
|  property_actris | co_list_agent_preferred_phone | character varying | 16 | YES |  | varchar
|  property_actris | co_list_agent_preferred_phone_ext | character varying | 10 | YES |  | varchar
|  property_actris | co_list_agent_state_license | character varying | 50 | YES |  | varchar
|  property_actris | co_list_agent_toll_free_phone | character varying | 16 | YES |  | varchar
|  property_actris | co_list_agent_url | character varying | 8000 | YES |  | varchar
|  property_actris | co_list_agent_voice_mail | character varying | 16 | YES |  | varchar
|  property_actris | co_list_agent_voice_mail_ext | character varying | 10 | YES |  | varchar
|  property_actris | co_list_office | bigint |  | YES |  | int8
|  property_actris | co_list_office_aor | character varying | 50 | YES |  | varchar
|  property_actris | co_list_office_email | character varying | 80 | YES |  | varchar
|  property_actris | co_list_office_fax | character varying | 16 | YES |  | varchar
|  property_actris | co_list_office_key | character varying | 255 | YES |  | varchar
|  property_actris | co_list_office_mls_id | character varying | 25 | YES |  | varchar
|  property_actris | co_list_office_name | character varying | 255 | YES |  | varchar
|  property_actris | co_list_office_national_association_id | character varying | 25 | YES |  | varchar
|  property_actris | co_list_office_phone | character varying | 16 | YES |  | varchar
|  property_actris | co_list_office_phone_ext | character varying | 10 | YES |  | varchar
|  property_actris | co_list_office_url | character varying | 8000 | YES |  | varchar
|  property_actris | common_interest | character varying | 25 | YES |  | varchar
|  property_actris | common_walls | ARRAY |  | YES |  | _text
|  property_actris | community_features | ARRAY |  | YES |  | _text
|  property_actris | compensation_comments | character varying | 255 | YES |  | varchar
|  property_actris | comp_sale_yn | boolean |  | YES |  | bool
|  property_actris | concessions | character varying | 25 | YES |  | varchar
|  property_actris | concessions_amount | numeric |  | YES |  | numeric
|  property_actris | concessions_comments | character varying | 200 | YES |  | varchar
|  property_actris | construction_materials | ARRAY |  | YES |  | _text
|  property_actris | continent_region | character varying | 150 | YES |  | varchar
|  property_actris | contingency | character varying | 1024 | YES |  | varchar
|  property_actris | contingent_date | date |  | YES |  | date
|  property_actris | contract_status_change_date | date |  | YES |  | date
|  property_actris | cooling | ARRAY |  | YES |  | _text
|  property_actris | cooling_yn | boolean |  | YES |  | bool
|  property_actris | copyright_notice | character varying | 500 | YES |  | varchar
|  property_actris | country | character varying | 2 | YES |  | varchar
|  property_actris | country_region | character varying | 150 | YES |  | varchar
|  property_actris | county_or_parish | character varying | 50 | YES |  | varchar
|  property_actris | covered_spaces | numeric |  | YES |  | numeric
|  property_actris | crops_included_yn | boolean |  | YES |  | bool
|  property_actris | cross_street | character varying | 50 | YES |  | varchar
|  property_actris | cultivated_area | numeric |  | YES |  | numeric
|  property_actris | cumulative_days_on_market | numeric |  | YES |  | numeric
|  property_actris | current_financing | ARRAY |  | YES |  | _text
|  property_actris | current_use | ARRAY |  | YES |  | _text
|  property_actris | days_in_mls | numeric |  | YES |  | numeric
|  property_actris | days_on_market | numeric |  | YES |  | numeric
|  property_actris | days_on_site | numeric |  | YES |  | numeric
|  property_actris | development_status | ARRAY |  | YES |  | _text
|  property_actris | direction_faces | character varying | 25 | YES |  | varchar
|  property_actris | directions | character varying | 1024 | YES |  | varchar
|  property_actris | disclaimer | character varying | 500 | YES |  | varchar
|  property_actris | disclosures | ARRAY |  | YES |  | _text
|  property_actris | distance_to_bus_comments | character varying | 255 | YES |  | varchar
|  property_actris | distance_to_bus_numeric | numeric |  | YES |  | numeric
|  property_actris | distance_to_bus_units | character varying | 25 | YES |  | varchar
|  property_actris | distance_to_electric_comments | character varying | 255 | YES |  | varchar
|  property_actris | distance_to_electric_numeric | numeric |  | YES |  | numeric
|  property_actris | distance_to_electric_units | character varying | 25 | YES |  | varchar
|  property_actris | distance_to_freeway_comments | character varying | 255 | YES |  | varchar
|  property_actris | distance_to_freeway_numeric | numeric |  | YES |  | numeric
|  property_actris | distance_to_freeway_units | character varying | 25 | YES |  | varchar
|  property_actris | distance_to_gas_comments | character varying | 255 | YES |  | varchar
|  property_actris | distance_to_gas_numeric | numeric |  | YES |  | numeric
|  property_actris | distance_to_gas_units | character varying | 25 | YES |  | varchar
|  property_actris | distance_to_phone_service_comments | character varying | 255 | YES |  | varchar
|  property_actris | distance_to_phone_service_numeric | numeric |  | YES |  | numeric
|  property_actris | distance_to_phone_service_units | character varying | 25 | YES |  | varchar
|  property_actris | distance_to_placeof_worship_comments | character varying | 255 | YES |  | varchar
|  property_actris | distance_to_placeof_worship_numeric | numeric |  | YES |  | numeric
|  property_actris | distance_to_placeof_worship_units | character varying | 25 | YES |  | varchar
|  property_actris | distance_to_school_bus_comments | character varying | 255 | YES |  | varchar
|  property_actris | distance_to_school_bus_numeric | numeric |  | YES |  | numeric
|  property_actris | distance_to_school_bus_units | character varying | 25 | YES |  | varchar
|  property_actris | distance_to_schools_comments | character varying | 255 | YES |  | varchar
|  property_actris | distance_to_schools_numeric | numeric |  | YES |  | numeric
|  property_actris | distance_to_schools_units | character varying | 25 | YES |  | varchar
|  property_actris | distance_to_sewer_comments | character varying | 255 | YES |  | varchar
|  property_actris | distance_to_sewer_numeric | numeric |  | YES |  | numeric
|  property_actris | distance_to_sewer_units | character varying | 25 | YES |  | varchar
|  property_actris | distance_to_shopping_comments | character varying | 255 | YES |  | varchar
|  property_actris | distance_to_shopping_numeric | numeric |  | YES |  | numeric
|  property_actris | distance_to_shopping_units | character varying | 25 | YES |  | varchar
|  property_actris | distance_to_street_comments | character varying | 255 | YES |  | varchar
|  property_actris | distance_to_street_numeric | numeric |  | YES |  | numeric
|  property_actris | distance_to_street_units | character varying | 25 | YES |  | varchar
|  property_actris | distance_to_water_comments | character varying | 255 | YES |  | varchar
|  property_actris | distance_to_water_numeric | numeric |  | YES |  | numeric
|  property_actris | distance_to_water_units | character varying | 25 | YES |  | varchar
|  property_actris | documents_available | ARRAY |  | YES |  | _text
|  property_actris | documents_change_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  property_actris | documents_count | numeric |  | YES |  | numeric
|  property_actris | doh1 | character varying | 25 | YES |  | varchar
|  property_actris | doh2 | character varying | 25 | YES |  | varchar
|  property_actris | doh3 | character varying | 25 | YES |  | varchar
|  property_actris | door_features | ARRAY |  | YES |  | _text
|  property_actris | dual_or_variable_rate_commission_yn | boolean |  | YES |  | bool
|  property_actris | electric | ARRAY |  | YES |  | _text
|  property_actris | electric_expense | numeric |  | YES |  | numeric
|  property_actris | electric_on_property_yn | boolean |  | YES |  | bool
|  property_actris | elementary_school | character varying | 50 | YES |  | varchar
|  property_actris | elementary_school_district | character varying | 50 | YES |  | varchar
|  property_actris | elevation | numeric |  | YES |  | numeric
|  property_actris | elevation_units | character varying | 10 | YES |  | varchar
|  property_actris | entry_level | numeric |  | YES |  | numeric
|  property_actris | entry_location | character varying | 50 | YES |  | varchar
|  property_actris | exclusions | character varying | 1024 | YES |  | varchar
|  property_actris | existing_lease_type | ARRAY |  | YES |  | _text
|  property_actris | expiration_date | date |  | YES |  | date
|  property_actris | exterior_features | ARRAY |  | YES |  | _text
|  property_actris | farm_credit_service_incl_yn | boolean |  | YES |  | bool
|  property_actris | farm_land_area_source | character varying | 50 | YES |  | varchar
|  property_actris | farm_land_area_units | character varying | 25 | YES |  | varchar
|  property_actris | fencing | ARRAY |  | YES |  | _text
|  property_actris | fha_eligibility | character varying | 25 | YES |  | varchar
|  property_actris | financial_data_source | ARRAY |  | YES |  | _text
|  property_actris | fireplace_features | ARRAY |  | YES |  | _text
|  property_actris | fireplaces_total | numeric |  | YES |  | numeric
|  property_actris | fireplace_yn | boolean |  | YES |  | bool
|  property_actris | flooring | ARRAY |  | YES |  | _text
|  property_actris | foundation_area | numeric |  | YES |  | numeric
|  property_actris | foundation_details | ARRAY |  | YES |  | _text
|  property_actris | frontage_length | character varying | 255 | YES |  | varchar
|  property_actris | frontage_type | ARRAY |  | YES |  | _text
|  property_actris | fuel_expense | numeric |  | YES |  | numeric
|  property_actris | furnished | character varying | 50 | YES |  | varchar
|  property_actris | furniture_replacement_expense | numeric |  | YES |  | numeric
|  property_actris | garage_spaces | numeric |  | YES |  | numeric
|  property_actris | garage_yn | boolean |  | YES |  | bool
|  property_actris | gardener_expense | numeric |  | YES |  | numeric
|  property_actris | grazing_permits_blm_yn | boolean |  | YES |  | bool
|  property_actris | grazing_permits_forest_service_yn | boolean |  | YES |  | bool
|  property_actris | grazing_permits_private_yn | boolean |  | YES |  | bool
|  property_actris | green_building_verification | jsonb |  | YES |  | jsonb
|  property_actris | green_building_verification_type | ARRAY |  | YES |  | _text
|  property_actris | green_energy_efficient | ARRAY |  | YES |  | _text
|  property_actris | green_energy_generation | ARRAY |  | YES |  | _text
|  property_actris | green_indoor_air_quality | ARRAY |  | YES |  | _text
|  property_actris | green_location | ARRAY |  | YES |  | _text
|  property_actris | green_sustainability | ARRAY |  | YES |  | _text
|  property_actris | green_verification_yn | boolean |  | YES |  | bool
|  property_actris | green_water_conservation | ARRAY |  | YES |  | _text
|  property_actris | gross_income | numeric |  | YES |  | numeric
|  property_actris | gross_living_area_ansi | numeric |  | YES |  | numeric
|  property_actris | gross_scheduled_income | numeric |  | YES |  | numeric
|  property_actris | habitable_residence_yn | boolean |  | YES |  | bool
|  property_actris | heating | ARRAY |  | YES |  | _text
|  property_actris | heating_yn | boolean |  | YES |  | bool
|  property_actris | high_school | character varying | 50 | YES |  | varchar
|  property_actris | high_school_district | character varying | 50 | YES |  | varchar
|  property_actris | history_transactional | jsonb |  | YES |  | jsonb
|  property_actris | home_warranty_yn | boolean |  | YES |  | bool
|  property_actris | horse_amenities | ARRAY |  | YES |  | _text
|  property_actris | horse_yn | boolean |  | YES |  | bool
|  property_actris | hours_days_of_operation | ARRAY |  | YES |  | _text
|  property_actris | hours_days_of_operation_description | character varying | 255 | YES |  | varchar
|  property_actris | inclusions | character varying | 1024 | YES |  | varchar
|  property_actris | income_includes | ARRAY |  | YES |  | _text
|  property_actris | insurance_expense | numeric |  | YES |  | numeric
|  property_actris | interior_features | ARRAY |  | YES |  | _text
|  property_actris | internet_address_display_yn | boolean |  | YES |  | bool
|  property_actris | internet_automated_valuation_display_yn | boolean |  | YES |  | bool
|  property_actris | internet_consumer_comment_yn | boolean |  | YES |  | bool
|  property_actris | internet_entire_listing_display_yn | boolean |  | YES |  | bool
|  property_actris | irrigation_source | ARRAY |  | YES |  | _text
|  property_actris | irrigation_water_rights_acres | numeric |  | YES |  | numeric
|  property_actris | irrigation_water_rights_yn | boolean |  | YES |  | bool
|  property_actris | labor_information | ARRAY |  | YES |  | _text
|  property_actris | land_lease_amount | numeric |  | YES |  | numeric
|  property_actris | land_lease_amount_frequency | character varying | 25 | YES |  | varchar
|  property_actris | land_lease_expiration_date | date |  | YES |  | date
|  property_actris | land_lease_yn | boolean |  | YES |  | bool
|  property_actris | latitude | numeric |  | YES |  | numeric
|  property_actris | laundry_features | ARRAY |  | YES |  | _text
|  property_actris | leasable_area | numeric |  | YES |  | numeric
|  property_actris | leasable_area_units | character varying | 25 | YES |  | varchar
|  property_actris | lease_amount | numeric |  | YES |  | numeric
|  property_actris | lease_amount_frequency | character varying | 25 | YES |  | varchar
|  property_actris | lease_assignable_yn | boolean |  | YES |  | bool
|  property_actris | lease_considered_yn | boolean |  | YES |  | bool
|  property_actris | lease_expiration | date |  | YES |  | date
|  property_actris | lease_renewal_compensation | ARRAY |  | YES |  | _text
|  property_actris | lease_renewal_option_yn | boolean |  | YES |  | bool
|  property_actris | lease_term | character varying | 25 | YES |  | varchar
|  property_actris | levels | ARRAY |  | YES |  | _text
|  property_actris | license1 | character varying | 25 | YES |  | varchar
|  property_actris | license2 | character varying | 25 | YES |  | varchar
|  property_actris | license3 | character varying | 25 | YES |  | varchar
|  property_actris | licenses_expense | numeric |  | YES |  | numeric
|  property_actris | list_agent | bigint |  | YES |  | int8
|  property_actris | list_agent_aor | character varying | 50 | YES |  | varchar
|  property_actris | list_agent_designation | ARRAY |  | YES |  | _text
|  property_actris | list_agent_direct_phone | character varying | 16 | YES |  | varchar
|  property_actris | list_agent_email | character varying | 80 | YES |  | varchar
|  property_actris | list_agent_fax | character varying | 16 | YES |  | varchar
|  property_actris | list_agent_first_name | character varying | 50 | YES |  | varchar
|  property_actris | list_agent_full_name | character varying | 150 | YES |  | varchar
|  property_actris | list_agent_home_phone | character varying | 16 | YES |  | varchar
|  property_actris | list_agent_key | character varying | 255 | YES |  | varchar
|  property_actris | list_agent_last_name | character varying | 50 | YES |  | varchar
|  property_actris | list_agent_middle_name | character varying | 50 | YES |  | varchar
|  property_actris | list_agent_mls_id | character varying | 25 | YES |  | varchar
|  property_actris | list_agent_mobile_phone | character varying | 16 | YES |  | varchar
|  property_actris | list_agent_name_prefix | character varying | 10 | YES |  | varchar
|  property_actris | list_agent_name_suffix | character varying | 10 | YES |  | varchar
|  property_actris | list_agent_national_association_id | character varying | 25 | YES |  | varchar
|  property_actris | list_agent_office_phone | character varying | 16 | YES |  | varchar
|  property_actris | list_agent_office_phone_ext | character varying | 10 | YES |  | varchar
|  property_actris | list_agent_pager | character varying | 16 | YES |  | varchar
|  property_actris | list_agent_preferred_phone | character varying | 16 | YES |  | varchar
|  property_actris | list_agent_preferred_phone_ext | character varying | 10 | YES |  | varchar
|  property_actris | list_agent_state_license | character varying | 50 | YES |  | varchar
|  property_actris | list_agent_toll_free_phone | character varying | 16 | YES |  | varchar
|  property_actris | list_agent_url | character varying | 8000 | YES |  | varchar
|  property_actris | list_agent_voice_mail | character varying | 16 | YES |  | varchar
|  property_actris | list_agent_voice_mail_ext | character varying | 10 | YES |  | varchar
|  property_actris | list_aor | character varying | 50 | YES |  | varchar
|  property_actris | listing_agreement | character varying | 50 | YES |  | varchar
|  property_actris | listing_contract_date | date |  | YES |  | date
|  property_actris | listing_id | character varying | 255 | YES |  | varchar
|  property_actris | listing_key | character varying | 255 | YES |  | varchar
|  property_actris | listing_service | character varying | 25 | YES |  | varchar
|  property_actris | listing_terms | ARRAY |  | YES |  | _text
|  property_actris | listing_url | character varying | 8000 | YES |  | varchar
|  property_actris | listing_url_description | character varying | 30 | YES |  | varchar
|  property_actris | list_office | bigint |  | YES |  | int8
|  property_actris | list_office_aor | character varying | 50 | YES |  | varchar
|  property_actris | list_office_email | character varying | 80 | YES |  | varchar
|  property_actris | list_office_fax | character varying | 16 | YES |  | varchar
|  property_actris | list_office_key | character varying | 255 | YES |  | varchar
|  property_actris | list_office_mls_id | character varying | 25 | YES |  | varchar
|  property_actris | list_office_name | character varying | 255 | YES |  | varchar
|  property_actris | list_office_national_association_id | character varying | 25 | YES |  | varchar
|  property_actris | list_office_phone | character varying | 16 | YES |  | varchar
|  property_actris | list_office_phone_ext | character varying | 10 | YES |  | varchar
|  property_actris | list_office_url | character varying | 8000 | YES |  | varchar
|  property_actris | list_price | numeric |  | YES |  | numeric
|  property_actris | list_price_low | numeric |  | YES |  | numeric
|  property_actris | list_team | bigint |  | YES |  | int8
|  property_actris | list_team_key | character varying | 255 | YES |  | varchar
|  property_actris | list_team_name | character varying | 50 | YES |  | varchar
|  property_actris | living_area | numeric |  | YES |  | numeric
|  property_actris | living_area_source | character varying | 50 | YES |  | varchar
|  property_actris | living_area_units | character varying | 25 | YES |  | varchar
|  property_actris | lock_box_location | character varying | 255 | YES |  | varchar
|  property_actris | lock_box_serial_number | character varying | 25 | YES |  | varchar
|  property_actris | lock_box_type | ARRAY |  | YES |  | _text
|  property_actris | longitude | numeric |  | YES |  | numeric
|  property_actris | lot_dimensions_source | character varying | 50 | YES |  | varchar
|  property_actris | lot_features | ARRAY |  | YES |  | _text
|  property_actris | lot_size_acres | numeric |  | YES |  | numeric
|  property_actris | lot_size_area | numeric |  | YES |  | numeric
|  property_actris | lot_size_dimensions | character varying | 150 | YES |  | varchar
|  property_actris | lot_size_source | character varying | 50 | YES |  | varchar
|  property_actris | lot_size_square_feet | numeric |  | YES |  | numeric
|  property_actris | lot_size_units | character varying | 25 | YES |  | varchar
|  property_actris | main_level_bathrooms | numeric |  | YES |  | numeric
|  property_actris | main_level_bedrooms | numeric |  | YES |  | numeric
|  property_actris | maintenance_expense | numeric |  | YES |  | numeric
|  property_actris | major_change_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  property_actris | major_change_type | character varying | 255 | YES |  | varchar
|  property_actris | make | character varying | 50 | YES |  | varchar
|  property_actris | manager_expense | numeric |  | YES |  | numeric
|  property_actris | map_coordinate | character varying | 25 | YES |  | varchar
|  property_actris | map_coordinate_source | character varying | 25 | YES |  | varchar
|  property_actris | map_url | character varying | 8000 | YES |  | varchar
|  property_actris | media | jsonb |  | YES |  | jsonb
|  property_actris | middle_or_junior_school | character varying | 50 | YES |  | varchar
|  property_actris | middle_or_junior_school_district | character varying | 50 | YES |  | varchar
|  property_actris | mls_area_major | character varying | 50 | YES |  | varchar
|  property_actris | mls_area_minor | character varying | 50 | YES |  | varchar
|  property_actris | mls_status | character varying | 50 | YES |  | varchar
|  property_actris | mobile_dim_units | character varying | 25 | YES |  | varchar
|  property_actris | mobile_home_remains_yn | boolean |  | YES |  | bool
|  property_actris | mobile_length | numeric |  | YES |  | numeric
|  property_actris | mobile_width | numeric |  | YES |  | numeric
|  property_actris | model | character varying | 50 | YES |  | varchar
|  property_actris | modification_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  property_actris | net_operating_income | numeric |  | YES |  | numeric
|  property_actris | new_construction_yn | boolean |  | YES |  | bool
|  property_actris | new_taxes_expense | numeric |  | YES |  | numeric
|  property_actris | number_of_buildings | numeric |  | YES |  | numeric
|  property_actris | number_of_full_time_employees | numeric |  | YES |  | numeric
|  property_actris | number_of_lots | numeric |  | YES |  | numeric
|  property_actris | number_of_pads | numeric |  | YES |  | numeric
|  property_actris | number_of_part_time_employees | numeric |  | YES |  | numeric
|  property_actris | number_of_separate_electric_meters | numeric |  | YES |  | numeric
|  property_actris | number_of_separate_gas_meters | numeric |  | YES |  | numeric
|  property_actris | number_of_separate_water_meters | numeric |  | YES |  | numeric
|  property_actris | number_of_units_in_community | numeric |  | YES |  | numeric
|  property_actris | number_of_units_leased | numeric |  | YES |  | numeric
|  property_actris | number_of_units_mo_mo | numeric |  | YES |  | numeric
|  property_actris | number_of_units_total | numeric |  | YES |  | numeric
|  property_actris | number_of_units_vacant | numeric |  | YES |  | numeric
|  property_actris | occupant_name | character varying | 50 | YES |  | varchar
|  property_actris | occupant_phone | character varying | 16 | YES |  | varchar
|  property_actris | occupant_type | character varying | 50 | YES |  | varchar
|  property_actris | off_market_date | date |  | YES |  | date
|  property_actris | off_market_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  property_actris | on_market_date | date |  | YES |  | date
|  property_actris | on_market_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  property_actris | open_house | jsonb |  | YES |  | jsonb
|  property_actris | open_house_modification_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  property_actris | open_parking_spaces | numeric |  | YES |  | numeric
|  property_actris | open_parking_yn | boolean |  | YES |  | bool
|  property_actris | operating_expense | numeric |  | YES |  | numeric
|  property_actris | operating_expense_includes | ARRAY |  | YES |  | _text
|  property_actris | original_entry_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  property_actris | original_list_price | numeric |  | YES |  | numeric
|  property_actris | originating_system | bigint |  | YES |  | int8
|  property_actris | originating_system_id | character varying | 25 | YES |  | varchar
|  property_actris | originating_system_key | character varying | 255 | YES |  | varchar
|  property_actris | originating_system_name | character varying | 255 | YES |  | varchar
|  property_actris | other_equipment | ARRAY |  | YES |  | _text
|  property_actris | other_expense | numeric |  | YES |  | numeric
|  property_actris | other_parking | character varying | 1024 | YES |  | varchar
|  property_actris | other_structures | ARRAY |  | YES |  | _text
|  property_actris | owner_name | character varying | 50 | YES |  | varchar
|  property_actris | owner_pays | ARRAY |  | YES |  | _text
|  property_actris | owner_phone | character varying | 16 | YES |  | varchar
|  property_actris | ownership | character varying | 1024 | YES |  | varchar
|  property_actris | ownership_type | character varying | 50 | YES |  | varchar
|  property_actris | parcel_number | character varying | 50 | YES |  | varchar
|  property_actris | parking_features | ARRAY |  | YES |  | _text
|  property_actris | parking_total | numeric |  | YES |  | numeric
|  property_actris | park_manager_name | character varying | 50 | YES |  | varchar
|  property_actris | park_manager_phone | character varying | 16 | YES |  | varchar
|  property_actris | park_name | character varying | 50 | YES |  | varchar
|  property_actris | pasture_area | numeric |  | YES |  | numeric
|  property_actris | patio_and_porch_features | ARRAY |  | YES |  | _text
|  property_actris | pending_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  property_actris | pest_control_expense | numeric |  | YES |  | numeric
|  property_actris | pets_allowed | ARRAY |  | YES |  | _text
|  property_actris | photos_change_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  property_actris | photos_count | numeric |  | YES |  | numeric
|  property_actris | pool_expense | numeric |  | YES |  | numeric
|  property_actris | pool_features | ARRAY |  | YES |  | _text
|  property_actris | pool_private_yn | boolean |  | YES |  | bool
|  property_actris | possession | ARRAY |  | YES |  | _text
|  property_actris | possible_use | ARRAY |  | YES |  | _text
|  property_actris | postal_city | character varying | 50 | YES |  | varchar
|  property_actris | postal_code | character varying | 10 | YES |  | varchar
|  property_actris | postal_code_plus4 | character varying | 4 | YES |  | varchar
|  property_actris | power_production | jsonb |  | YES |  | jsonb
|  property_actris | power_production_type | ARRAY |  | YES |  | _text
|  property_actris | power_production_yn | boolean |  | YES |  | bool
|  property_actris | previous_list_price | numeric |  | YES |  | numeric
|  property_actris | price_change_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  property_actris | private_office_remarks | character varying | 4000 | YES |  | varchar
|  property_actris | private_remarks | character varying | 4000 | YES |  | varchar
|  property_actris | professional_management_expense | numeric |  | YES |  | numeric
|  property_actris | property_attached_yn | boolean |  | YES |  | bool
|  property_actris | property_condition | ARRAY |  | YES |  | _text
|  property_actris | property_sub_type | character varying | 50 | YES |  | varchar
|  property_actris | property_time_zone_name | character varying | 150 | YES |  | varchar
|  property_actris | property_time_zone_observes_dst_yn | boolean |  | YES |  | bool
|  property_actris | property_time_zone_standard_offset | numeric |  | YES |  | numeric
|  property_actris | property_type | character varying | 50 | YES |  | varchar
|  property_actris | public_remarks | character varying | 4000 | YES |  | varchar
|  property_actris | public_survey_range | character varying | 20 | YES |  | varchar
|  property_actris | public_survey_section | character varying | 20 | YES |  | varchar
|  property_actris | public_survey_township | character varying | 20 | YES |  | varchar
|  property_actris | purchase_contract_date | date |  | YES |  | date
|  property_actris | range_area | numeric |  | YES |  | numeric
|  property_actris | rent_control_yn | boolean |  | YES |  | bool
|  property_actris | rent_includes | ARRAY |  | YES |  | _text
|  property_actris | road_frontage_type | ARRAY |  | YES |  | _text
|  property_actris | road_responsibility | ARRAY |  | YES |  | _text
|  property_actris | road_surface_type | ARRAY |  | YES |  | _text
|  property_actris | roof | ARRAY |  | YES |  | _text
|  property_actris | rooms | jsonb |  | YES |  | jsonb
|  property_actris | rooms_total | numeric |  | YES |  | numeric
|  property_actris | room_type | ARRAY |  | YES |  | _text
|  property_actris | rv_parking_dimensions | character varying | 50 | YES |  | varchar
|  property_actris | seating_capacity | numeric |  | YES |  | numeric
|  property_actris | security_features | ARRAY |  | YES |  | _text
|  property_actris | senior_community_yn | boolean |  | YES |  | bool
|  property_actris | serial_u | character varying | 25 | YES |  | varchar
|  property_actris | serial_x | character varying | 25 | YES |  | varchar
|  property_actris | serial_xx | character varying | 25 | YES |  | varchar
|  property_actris | sewer | ARRAY |  | YES |  | _text
|  property_actris | showing_advance_notice | numeric |  | YES |  | numeric
|  property_actris | showing_attended_yn | boolean |  | YES |  | bool
|  property_actris | showing_considerations | ARRAY |  | YES |  | _text
|  property_actris | showing_contact_name | character varying | 40 | YES |  | varchar
|  property_actris | showing_contact_phone | character varying | 16 | YES |  | varchar
|  property_actris | showing_contact_phone_ext | character varying | 10 | YES |  | varchar
|  property_actris | showing_contact_type | ARRAY |  | YES |  | _text
|  property_actris | showing_days | ARRAY |  | YES |  | _text
|  property_actris | showing_end_time | timestamp with time zone |  | YES |  | timestamptz
|  property_actris | showing_instructions | character varying | 4000 | YES |  | varchar
|  property_actris | showing_requirements | ARRAY |  | YES |  | _text
|  property_actris | showing_service_name | character varying | 50 | YES |  | varchar
|  property_actris | showing_start_time | timestamp with time zone |  | YES |  | timestamptz
|  property_actris | sign_on_property_yn | boolean |  | YES |  | bool
|  property_actris | simple_days_on_market | numeric |  | YES |  | numeric
|  property_actris | skirt | ARRAY |  | YES |  | _text
|  property_actris | social_media | jsonb |  | YES |  | jsonb
|  property_actris | source_system | bigint |  | YES |  | int8
|  property_actris | source_system_id | character varying | 25 | YES |  | varchar
|  property_actris | source_system_key | character varying | 255 | YES |  | varchar
|  property_actris | source_system_name | character varying | 255 | YES |  | varchar
|  property_actris | spa_features | ARRAY |  | YES |  | _text
|  property_actris | spa_yn | boolean |  | YES |  | bool
|  property_actris | special_licenses | ARRAY |  | YES |  | _text
|  property_actris | special_listing_conditions | ARRAY |  | YES |  | _text
|  property_actris | standard_status | character varying | 25 | YES |  | varchar
|  property_actris | start_showing_date | date |  | YES |  | date
|  property_actris | state_or_province | character varying | 2 | YES |  | varchar
|  property_actris | state_region | character varying | 150 | YES |  | varchar
|  property_actris | status_change_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  property_actris | stories | numeric |  | YES |  | numeric
|  property_actris | stories_total | numeric |  | YES |  | numeric
|  property_actris | street_additional_info | character varying | 50 | YES |  | varchar
|  property_actris | street_dir_prefix | character varying | 15 | YES |  | varchar
|  property_actris | street_dir_suffix | character varying | 15 | YES |  | varchar
|  property_actris | street_name | character varying | 50 | YES |  | varchar
|  property_actris | street_number | character varying | 25 | YES |  | varchar
|  property_actris | street_number_numeric | numeric |  | YES |  | numeric
|  property_actris | street_suffix | character varying | 25 | YES |  | varchar
|  property_actris | street_suffix_modifier | character varying | 25 | YES |  | varchar
|  property_actris | structure_type | ARRAY |  | YES |  | _text
|  property_actris | sub_agency_compensation | character varying | 25 | YES |  | varchar
|  property_actris | sub_agency_compensation_type | character varying | 25 | YES |  | varchar
|  property_actris | subdivision_name | character varying | 50 | YES |  | varchar
|  property_actris | supplies_expense | numeric |  | YES |  | numeric
|  property_actris | syndicate_to | ARRAY |  | YES |  | _text
|  property_actris | syndication_remarks | character varying | 4000 | YES |  | varchar
|  property_actris | tax_annual_amount | numeric |  | YES |  | numeric
|  property_actris | tax_annual_amount_per_living_area_unit | numeric |  | YES |  | numeric
|  property_actris | tax_annual_amount_per_square_foot | numeric |  | YES |  | numeric
|  property_actris | tax_assessed_value | numeric |  | YES |  | numeric
|  property_actris | tax_block | character varying | 25 | YES |  | varchar
|  property_actris | tax_book_number | character varying | 25 | YES |  | varchar
|  property_actris | tax_legal_description | character varying | 6000 | YES |  | varchar
|  property_actris | tax_lot | character varying | 25 | YES |  | varchar
|  property_actris | tax_map_number | character varying | 25 | YES |  | varchar
|  property_actris | tax_other_annual_assessment_amount | numeric |  | YES |  | numeric
|  property_actris | tax_parcel_letter | character varying | 25 | YES |  | varchar
|  property_actris | tax_status_current | ARRAY |  | YES |  | _text
|  property_actris | tax_tract | character varying | 25 | YES |  | varchar
|  property_actris | tax_year | numeric |  | YES |  | numeric
|  property_actris | tenant_pays | ARRAY |  | YES |  | _text
|  property_actris | topography | character varying | 255 | YES |  | varchar
|  property_actris | total_actual_rent | numeric |  | YES |  | numeric
|  property_actris | township | character varying | 50 | YES |  | varchar
|  property_actris | transaction_broker_compensation | character varying | 25 | YES |  | varchar
|  property_actris | transaction_broker_compensation_type | character varying | 25 | YES |  | varchar
|  property_actris | trash_expense | numeric |  | YES |  | numeric
|  property_actris | unit_number | character varying | 25 | YES |  | varchar
|  property_actris | units_furnished | character varying | 25 | YES |  | varchar
|  property_actris | unit_types | jsonb |  | YES |  | jsonb
|  property_actris | unit_type_type | ARRAY |  | YES |  | _text
|  property_actris | universal_property_id | character varying | 128 | YES |  | varchar
|  property_actris | universal_property_sub_id | character varying | 128 | YES |  | varchar
|  property_actris | unparsed_address | character varying | 255 | YES |  | varchar
|  property_actris | utilities | ARRAY |  | YES |  | _text
|  property_actris | vacancy_allowance | numeric |  | YES |  | numeric
|  property_actris | vacancy_allowance_rate | numeric |  | YES |  | numeric
|  property_actris | vegetation | ARRAY |  | YES |  | _text
|  property_actris | videos_change_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  property_actris | videos_count | numeric |  | YES |  | numeric
|  property_actris | view | ARRAY |  | YES |  | _text
|  property_actris | view_yn | boolean |  | YES |  | bool
|  property_actris | virtual_tour_url_branded | character varying | 8000 | YES |  | varchar
|  property_actris | virtual_tour_url_unbranded | character varying | 8000 | YES |  | varchar
|  property_actris | walk_score | numeric |  | YES |  | numeric
|  property_actris | water_body_name | character varying | 50 | YES |  | varchar
|  property_actris | waterfront_features | ARRAY |  | YES |  | _text
|  property_actris | waterfront_yn | boolean |  | YES |  | bool
|  property_actris | water_sewer_expense | numeric |  | YES |  | numeric
|  property_actris | water_source | ARRAY |  | YES |  | _text
|  property_actris | window_features | ARRAY |  | YES |  | _text
|  property_actris | withdrawn_date | date |  | YES |  | date
|  property_actris | wooded_area | numeric |  | YES |  | numeric
|  property_actris | workmans_compensation_expense | numeric |  | YES |  | numeric
|  property_actris | year_built | numeric |  | YES |  | numeric
|  property_actris | year_built_details | character varying | 1024 | YES |  | varchar
|  property_actris | year_built_effective | numeric |  | YES |  | numeric
|  property_actris | year_built_source | character varying | 60 | YES |  | varchar
|  property_actris | year_established | numeric |  | YES |  | numeric
|  property_actris | years_current_owner | numeric |  | YES |  | numeric
|  property_actris | zoning | character varying | 25 | YES |  | varchar
|  property_actris | zoning_description | character varying | 255 | YES |  | varchar
|  property_actris | description_embedding | USER-DEFINED |  | YES |  | vector
|  property_actris | created_at | timestamp with time zone |  | YES | now() | timestamptz
|  property_actris | updated_at | timestamp with time zone |  | YES | now() | timestamptz
|  property_green_verification | id | bigint |  | NO | nextval('property_green_verification_id_seq'::regclass) | int8
|  property_green_verification | mls_id | integer |  | NO |  | int4
|  property_green_verification | green_building_verification_key | character varying | 255 | YES |  | varchar
|  property_green_verification | green_building_verification_type | character varying | 1024 | YES |  | varchar
|  property_green_verification | green_verification_body | character varying | 50 | YES |  | varchar
|  property_green_verification | green_verification_metric | numeric |  | YES |  | numeric
|  property_green_verification | green_verification_rating | character varying | 50 | YES |  | varchar
|  property_green_verification | green_verification_source | character varying | 25 | YES |  | varchar
|  property_green_verification | green_verification_status | character varying | 25 | YES |  | varchar
|  property_green_verification | green_verification_url | character varying | 8000 | YES |  | varchar
|  property_green_verification | green_verification_version | character varying | 25 | YES |  | varchar
|  property_green_verification | green_verification_year | numeric |  | YES |  | numeric
|  property_green_verification | history_transactional | jsonb |  | YES |  | jsonb
|  property_green_verification | listing | bigint |  | YES |  | int8
|  property_green_verification | listing_id | character varying | 255 | YES |  | varchar
|  property_green_verification | listing_key | character varying | 255 | YES |  | varchar
|  property_green_verification | modification_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  property_green_verification | created_at | timestamp with time zone |  | YES | now() | timestamptz
|  property_green_verification | updated_at | timestamp with time zone |  | YES | now() | timestamptz
|  property_mred | id | bigint |  | NO | nextval('property_id_seq'::regclass) | int8
|  property_mred | mls_id | integer |  | NO |  | int4
|  property_mred | above_grade_finished_area | numeric |  | YES |  | numeric
|  property_mred | above_grade_finished_area_source | character varying | 50 | YES |  | varchar
|  property_mred | above_grade_finished_area_units | character varying | 25 | YES |  | varchar
|  property_mred | above_grade_unfinished_area | numeric |  | YES |  | numeric
|  property_mred | above_grade_unfinished_area_source | character varying | 50 | YES |  | varchar
|  property_mred | above_grade_unfinished_area_units | character varying | 25 | YES |  | varchar
|  property_mred | access_code | character varying | 25 | YES |  | varchar
|  property_mred | accessibility_features | ARRAY |  | YES |  | _text
|  property_mred | activation_date | date |  | YES |  | date
|  property_mred | additional_parcels_description | character varying | 255 | YES |  | varchar
|  property_mred | additional_parcels_yn | boolean |  | YES |  | bool
|  property_mred | anchors_co_tenants | character varying | 1024 | YES |  | varchar
|  property_mred | appliances | ARRAY |  | YES |  | _text
|  property_mred | architectural_style | ARRAY |  | YES |  | _text
|  property_mred | association_amenities | ARRAY |  | YES |  | _text
|  property_mred | association_fee | numeric |  | YES |  | numeric
|  property_mred | association_fee2 | numeric |  | YES |  | numeric
|  property_mred | association_fee2_frequency | character varying | 25 | YES |  | varchar
|  property_mred | association_fee_frequency | character varying | 25 | YES |  | varchar
|  property_mred | association_fee_includes | ARRAY |  | YES |  | _text
|  property_mred | association_name | character varying | 50 | YES |  | varchar
|  property_mred | association_name2 | character varying | 50 | YES |  | varchar
|  property_mred | association_phone | character varying | 16 | YES |  | varchar
|  property_mred | association_phone2 | character varying | 16 | YES |  | varchar
|  property_mred | association_yn | boolean |  | YES |  | bool
|  property_mred | attached_garage_yn | boolean |  | YES |  | bool
|  property_mred | attribution_contact | character varying | 80 | YES |  | varchar
|  property_mred | availability_date | date |  | YES |  | date
|  property_mred | available_lease_type | ARRAY |  | YES |  | _text
|  property_mred | back_on_market_date | date |  | YES |  | date
|  property_mred | basement | ARRAY |  | YES |  | _text
|  property_mred | basement_yn | boolean |  | YES |  | bool
|  property_mred | bathrooms_full | numeric |  | YES |  | numeric
|  property_mred | bathrooms_half | numeric |  | YES |  | numeric
|  property_mred | bathrooms_one_quarter | numeric |  | YES |  | numeric
|  property_mred | bathrooms_partial | numeric |  | YES |  | numeric
|  property_mred | bathrooms_three_quarter | numeric |  | YES |  | numeric
|  property_mred | bathrooms_total_integer | numeric |  | YES |  | numeric
|  property_mred | bedrooms_possible | numeric |  | YES |  | numeric
|  property_mred | bedrooms_total | numeric |  | YES |  | numeric
|  property_mred | below_grade_finished_area | numeric |  | YES |  | numeric
|  property_mred | below_grade_finished_area_source | character varying | 50 | YES |  | varchar
|  property_mred | below_grade_finished_area_units | character varying | 25 | YES |  | varchar
|  property_mred | below_grade_unfinished_area | numeric |  | YES |  | numeric
|  property_mred | below_grade_unfinished_area_source | character varying | 50 | YES |  | varchar
|  property_mred | below_grade_unfinished_area_units | character varying | 25 | YES |  | varchar
|  property_mred | body_type | ARRAY |  | YES |  | _text
|  property_mred | builder_model | character varying | 50 | YES |  | varchar
|  property_mred | builder_name | character varying | 50 | YES |  | varchar
|  property_mred | building_area_source | character varying | 50 | YES |  | varchar
|  property_mred | building_area_total | numeric |  | YES |  | numeric
|  property_mred | building_area_units | character varying | 25 | YES |  | varchar
|  property_mred | building_features | ARRAY |  | YES |  | _text
|  property_mred | building_name | character varying | 50 | YES |  | varchar
|  property_mred | business_name | character varying | 255 | YES |  | varchar
|  property_mred | business_type | ARRAY |  | YES |  | _text
|  property_mred | buyer_agent | bigint |  | YES |  | int8
|  property_mred | buyer_agent_aor | character varying | 50 | YES |  | varchar
|  property_mred | buyer_agent_designation | ARRAY |  | YES |  | _text
|  property_mred | buyer_agent_direct_phone | character varying | 16 | YES |  | varchar
|  property_mred | buyer_agent_email | character varying | 80 | YES |  | varchar
|  property_mred | buyer_agent_fax | character varying | 16 | YES |  | varchar
|  property_mred | buyer_agent_first_name | character varying | 50 | YES |  | varchar
|  property_mred | buyer_agent_full_name | character varying | 150 | YES |  | varchar
|  property_mred | buyer_agent_home_phone | character varying | 16 | YES |  | varchar
|  property_mred | buyer_agent_key | character varying | 255 | YES |  | varchar
|  property_mred | buyer_agent_last_name | character varying | 50 | YES |  | varchar
|  property_mred | buyer_agent_middle_name | character varying | 50 | YES |  | varchar
|  property_mred | buyer_agent_mls_id | character varying | 25 | YES |  | varchar
|  property_mred | buyer_agent_mobile_phone | character varying | 16 | YES |  | varchar
|  property_mred | buyer_agent_name_prefix | character varying | 10 | YES |  | varchar
|  property_mred | buyer_agent_name_suffix | character varying | 10 | YES |  | varchar
|  property_mred | buyer_agent_national_association_id | character varying | 25 | YES |  | varchar
|  property_mred | buyer_agent_office_phone | character varying | 16 | YES |  | varchar
|  property_mred | buyer_agent_office_phone_ext | character varying | 10 | YES |  | varchar
|  property_mred | buyer_agent_pager | character varying | 16 | YES |  | varchar
|  property_mred | buyer_agent_preferred_phone | character varying | 16 | YES |  | varchar
|  property_mred | buyer_agent_preferred_phone_ext | character varying | 10 | YES |  | varchar
|  property_mred | buyer_agent_state_license | character varying | 50 | YES |  | varchar
|  property_mred | buyer_agent_toll_free_phone | character varying | 16 | YES |  | varchar
|  property_mred | buyer_agent_url | character varying | 8000 | YES |  | varchar
|  property_mred | buyer_agent_voice_mail | character varying | 16 | YES |  | varchar
|  property_mred | buyer_agent_voice_mail_ext | character varying | 10 | YES |  | varchar
|  property_mred | buyer_brokerage_compensation | character varying | 25 | YES |  | varchar
|  property_mred | buyer_brokerage_compensation_type | character varying | 25 | YES |  | varchar
|  property_mred | buyer_financing | ARRAY |  | YES |  | _text
|  property_mred | buyer_office | bigint |  | YES |  | int8
|  property_mred | buyer_office_aor | character varying | 50 | YES |  | varchar
|  property_mred | buyer_office_email | character varying | 80 | YES |  | varchar
|  property_mred | buyer_office_fax | character varying | 16 | YES |  | varchar
|  property_mred | buyer_office_key | character varying | 255 | YES |  | varchar
|  property_mred | buyer_office_mls_id | character varying | 25 | YES |  | varchar
|  property_mred | buyer_office_name | character varying | 255 | YES |  | varchar
|  property_mred | buyer_office_national_association_id | character varying | 25 | YES |  | varchar
|  property_mred | buyer_office_phone | character varying | 16 | YES |  | varchar
|  property_mred | buyer_office_phone_ext | character varying | 10 | YES |  | varchar
|  property_mred | buyer_office_url | character varying | 8000 | YES |  | varchar
|  property_mred | buyer_team | bigint |  | YES |  | int8
|  property_mred | buyer_team_key | character varying | 255 | YES |  | varchar
|  property_mred | buyer_team_name | character varying | 50 | YES |  | varchar
|  property_mred | cable_tv_expense | numeric |  | YES |  | numeric
|  property_mred | cancellation_date | date |  | YES |  | date
|  property_mred | cap_rate | numeric |  | YES |  | numeric
|  property_mred | carport_spaces | numeric |  | YES |  | numeric
|  property_mred | carport_yn | boolean |  | YES |  | bool
|  property_mred | carrier_route | character varying | 9 | YES |  | varchar
|  property_mred | city | character varying | 50 | YES |  | varchar
|  property_mred | city_region | character varying | 150 | YES |  | varchar
|  property_mred | close_date | date |  | YES |  | date
|  property_mred | close_price | numeric |  | YES |  | numeric
|  property_mred | co_buyer_agent | bigint |  | YES |  | int8
|  property_mred | co_buyer_agent_aor | character varying | 50 | YES |  | varchar
|  property_mred | co_buyer_agent_designation | ARRAY |  | YES |  | _text
|  property_mred | co_buyer_agent_direct_phone | character varying | 16 | YES |  | varchar
|  property_mred | co_buyer_agent_email | character varying | 80 | YES |  | varchar
|  property_mred | co_buyer_agent_fax | character varying | 16 | YES |  | varchar
|  property_mred | co_buyer_agent_first_name | character varying | 50 | YES |  | varchar
|  property_mred | co_buyer_agent_full_name | character varying | 150 | YES |  | varchar
|  property_mred | co_buyer_agent_home_phone | character varying | 16 | YES |  | varchar
|  property_mred | co_buyer_agent_key | character varying | 255 | YES |  | varchar
|  property_mred | co_buyer_agent_last_name | character varying | 50 | YES |  | varchar
|  property_mred | co_buyer_agent_middle_name | character varying | 50 | YES |  | varchar
|  property_mred | co_buyer_agent_mls_id | character varying | 25 | YES |  | varchar
|  property_mred | co_buyer_agent_mobile_phone | character varying | 16 | YES |  | varchar
|  property_mred | co_buyer_agent_name_prefix | character varying | 10 | YES |  | varchar
|  property_mred | co_buyer_agent_name_suffix | character varying | 10 | YES |  | varchar
|  property_mred | co_buyer_agent_national_association_id | character varying | 25 | YES |  | varchar
|  property_mred | co_buyer_agent_office_phone | character varying | 16 | YES |  | varchar
|  property_mred | co_buyer_agent_office_phone_ext | character varying | 10 | YES |  | varchar
|  property_mred | co_buyer_agent_pager | character varying | 16 | YES |  | varchar
|  property_mred | co_buyer_agent_preferred_phone | character varying | 16 | YES |  | varchar
|  property_mred | co_buyer_agent_preferred_phone_ext | character varying | 10 | YES |  | varchar
|  property_mred | co_buyer_agent_state_license | character varying | 50 | YES |  | varchar
|  property_mred | co_buyer_agent_toll_free_phone | character varying | 16 | YES |  | varchar
|  property_mred | co_buyer_agent_url | character varying | 8000 | YES |  | varchar
|  property_mred | co_buyer_agent_voice_mail | character varying | 16 | YES |  | varchar
|  property_mred | co_buyer_agent_voice_mail_ext | character varying | 10 | YES |  | varchar
|  property_mred | co_buyer_office | bigint |  | YES |  | int8
|  property_mred | co_buyer_office_aor | character varying | 50 | YES |  | varchar
|  property_mred | co_buyer_office_email | character varying | 80 | YES |  | varchar
|  property_mred | co_buyer_office_fax | character varying | 16 | YES |  | varchar
|  property_mred | co_buyer_office_key | character varying | 255 | YES |  | varchar
|  property_mred | co_buyer_office_mls_id | character varying | 25 | YES |  | varchar
|  property_mred | co_buyer_office_name | character varying | 255 | YES |  | varchar
|  property_mred | co_buyer_office_national_association_id | character varying | 25 | YES |  | varchar
|  property_mred | co_buyer_office_phone | character varying | 16 | YES |  | varchar
|  property_mred | co_buyer_office_phone_ext | character varying | 10 | YES |  | varchar
|  property_mred | co_buyer_office_url | character varying | 8000 | YES |  | varchar
|  property_mred | co_list_agent | bigint |  | YES |  | int8
|  property_mred | co_list_agent_aor | character varying | 50 | YES |  | varchar
|  property_mred | co_list_agent_designation | ARRAY |  | YES |  | _text
|  property_mred | co_list_agent_direct_phone | character varying | 16 | YES |  | varchar
|  property_mred | co_list_agent_email | character varying | 80 | YES |  | varchar
|  property_mred | co_list_agent_fax | character varying | 16 | YES |  | varchar
|  property_mred | co_list_agent_first_name | character varying | 50 | YES |  | varchar
|  property_mred | co_list_agent_full_name | character varying | 150 | YES |  | varchar
|  property_mred | co_list_agent_home_phone | character varying | 16 | YES |  | varchar
|  property_mred | co_list_agent_key | character varying | 255 | YES |  | varchar
|  property_mred | co_list_agent_last_name | character varying | 50 | YES |  | varchar
|  property_mred | co_list_agent_middle_name | character varying | 50 | YES |  | varchar
|  property_mred | co_list_agent_mls_id | character varying | 25 | YES |  | varchar
|  property_mred | co_list_agent_mobile_phone | character varying | 16 | YES |  | varchar
|  property_mred | co_list_agent_name_prefix | character varying | 10 | YES |  | varchar
|  property_mred | co_list_agent_name_suffix | character varying | 10 | YES |  | varchar
|  property_mred | co_list_agent_national_association_id | character varying | 25 | YES |  | varchar
|  property_mred | co_list_agent_office_phone | character varying | 16 | YES |  | varchar
|  property_mred | co_list_agent_office_phone_ext | character varying | 10 | YES |  | varchar
|  property_mred | co_list_agent_pager | character varying | 16 | YES |  | varchar
|  property_mred | co_list_agent_preferred_phone | character varying | 16 | YES |  | varchar
|  property_mred | co_list_agent_preferred_phone_ext | character varying | 10 | YES |  | varchar
|  property_mred | co_list_agent_state_license | character varying | 50 | YES |  | varchar
|  property_mred | co_list_agent_toll_free_phone | character varying | 16 | YES |  | varchar
|  property_mred | co_list_agent_url | character varying | 8000 | YES |  | varchar
|  property_mred | co_list_agent_voice_mail | character varying | 16 | YES |  | varchar
|  property_mred | co_list_agent_voice_mail_ext | character varying | 10 | YES |  | varchar
|  property_mred | co_list_office | bigint |  | YES |  | int8
|  property_mred | co_list_office_aor | character varying | 50 | YES |  | varchar
|  property_mred | co_list_office_email | character varying | 80 | YES |  | varchar
|  property_mred | co_list_office_fax | character varying | 16 | YES |  | varchar
|  property_mred | co_list_office_key | character varying | 255 | YES |  | varchar
|  property_mred | co_list_office_mls_id | character varying | 25 | YES |  | varchar
|  property_mred | co_list_office_name | character varying | 255 | YES |  | varchar
|  property_mred | co_list_office_national_association_id | character varying | 25 | YES |  | varchar
|  property_mred | co_list_office_phone | character varying | 16 | YES |  | varchar
|  property_mred | co_list_office_phone_ext | character varying | 10 | YES |  | varchar
|  property_mred | co_list_office_url | character varying | 8000 | YES |  | varchar
|  property_mred | common_interest | character varying | 25 | YES |  | varchar
|  property_mred | common_walls | ARRAY |  | YES |  | _text
|  property_mred | community_features | ARRAY |  | YES |  | _text
|  property_mred | compensation_comments | character varying | 255 | YES |  | varchar
|  property_mred | comp_sale_yn | boolean |  | YES |  | bool
|  property_mred | concessions | character varying | 25 | YES |  | varchar
|  property_mred | concessions_amount | numeric |  | YES |  | numeric
|  property_mred | concessions_comments | character varying | 200 | YES |  | varchar
|  property_mred | construction_materials | ARRAY |  | YES |  | _text
|  property_mred | continent_region | character varying | 150 | YES |  | varchar
|  property_mred | contingency | character varying | 1024 | YES |  | varchar
|  property_mred | contingent_date | date |  | YES |  | date
|  property_mred | contract_status_change_date | date |  | YES |  | date
|  property_mred | cooling | ARRAY |  | YES |  | _text
|  property_mred | cooling_yn | boolean |  | YES |  | bool
|  property_mred | copyright_notice | character varying | 500 | YES |  | varchar
|  property_mred | country | character varying | 2 | YES |  | varchar
|  property_mred | country_region | character varying | 150 | YES |  | varchar
|  property_mred | county_or_parish | character varying | 50 | YES |  | varchar
|  property_mred | covered_spaces | numeric |  | YES |  | numeric
|  property_mred | crops_included_yn | boolean |  | YES |  | bool
|  property_mred | cross_street | character varying | 50 | YES |  | varchar
|  property_mred | cultivated_area | numeric |  | YES |  | numeric
|  property_mred | cumulative_days_on_market | numeric |  | YES |  | numeric
|  property_mred | current_financing | ARRAY |  | YES |  | _text
|  property_mred | current_use | ARRAY |  | YES |  | _text
|  property_mred | days_in_mls | numeric |  | YES |  | numeric
|  property_mred | days_on_market | numeric |  | YES |  | numeric
|  property_mred | days_on_site | numeric |  | YES |  | numeric
|  property_mred | development_status | ARRAY |  | YES |  | _text
|  property_mred | direction_faces | character varying | 25 | YES |  | varchar
|  property_mred | directions | character varying | 1024 | YES |  | varchar
|  property_mred | disclaimer | character varying | 500 | YES |  | varchar
|  property_mred | disclosures | ARRAY |  | YES |  | _text
|  property_mred | distance_to_bus_comments | character varying | 255 | YES |  | varchar
|  property_mred | distance_to_bus_numeric | numeric |  | YES |  | numeric
|  property_mred | distance_to_bus_units | character varying | 25 | YES |  | varchar
|  property_mred | distance_to_electric_comments | character varying | 255 | YES |  | varchar
|  property_mred | distance_to_electric_numeric | numeric |  | YES |  | numeric
|  property_mred | distance_to_electric_units | character varying | 25 | YES |  | varchar
|  property_mred | distance_to_freeway_comments | character varying | 255 | YES |  | varchar
|  property_mred | distance_to_freeway_numeric | numeric |  | YES |  | numeric
|  property_mred | distance_to_freeway_units | character varying | 25 | YES |  | varchar
|  property_mred | distance_to_gas_comments | character varying | 255 | YES |  | varchar
|  property_mred | distance_to_gas_numeric | numeric |  | YES |  | numeric
|  property_mred | distance_to_gas_units | character varying | 25 | YES |  | varchar
|  property_mred | distance_to_phone_service_comments | character varying | 255 | YES |  | varchar
|  property_mred | distance_to_phone_service_numeric | numeric |  | YES |  | numeric
|  property_mred | distance_to_phone_service_units | character varying | 25 | YES |  | varchar
|  property_mred | distance_to_placeof_worship_comments | character varying | 255 | YES |  | varchar
|  property_mred | distance_to_placeof_worship_numeric | numeric |  | YES |  | numeric
|  property_mred | distance_to_placeof_worship_units | character varying | 25 | YES |  | varchar
|  property_mred | distance_to_school_bus_comments | character varying | 255 | YES |  | varchar
|  property_mred | distance_to_school_bus_numeric | numeric |  | YES |  | numeric
|  property_mred | distance_to_school_bus_units | character varying | 25 | YES |  | varchar
|  property_mred | distance_to_schools_comments | character varying | 255 | YES |  | varchar
|  property_mred | distance_to_schools_numeric | numeric |  | YES |  | numeric
|  property_mred | distance_to_schools_units | character varying | 25 | YES |  | varchar
|  property_mred | distance_to_sewer_comments | character varying | 255 | YES |  | varchar
|  property_mred | distance_to_sewer_numeric | numeric |  | YES |  | numeric
|  property_mred | distance_to_sewer_units | character varying | 25 | YES |  | varchar
|  property_mred | distance_to_shopping_comments | character varying | 255 | YES |  | varchar
|  property_mred | distance_to_shopping_numeric | numeric |  | YES |  | numeric
|  property_mred | distance_to_shopping_units | character varying | 25 | YES |  | varchar
|  property_mred | distance_to_street_comments | character varying | 255 | YES |  | varchar
|  property_mred | distance_to_street_numeric | numeric |  | YES |  | numeric
|  property_mred | distance_to_street_units | character varying | 25 | YES |  | varchar
|  property_mred | distance_to_water_comments | character varying | 255 | YES |  | varchar
|  property_mred | distance_to_water_numeric | numeric |  | YES |  | numeric
|  property_mred | distance_to_water_units | character varying | 25 | YES |  | varchar
|  property_mred | documents_available | ARRAY |  | YES |  | _text
|  property_mred | documents_change_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  property_mred | documents_count | numeric |  | YES |  | numeric
|  property_mred | doh1 | character varying | 25 | YES |  | varchar
|  property_mred | doh2 | character varying | 25 | YES |  | varchar
|  property_mred | doh3 | character varying | 25 | YES |  | varchar
|  property_mred | door_features | ARRAY |  | YES |  | _text
|  property_mred | dual_or_variable_rate_commission_yn | boolean |  | YES |  | bool
|  property_mred | electric | ARRAY |  | YES |  | _text
|  property_mred | electric_expense | numeric |  | YES |  | numeric
|  property_mred | electric_on_property_yn | boolean |  | YES |  | bool
|  property_mred | elementary_school | character varying | 50 | YES |  | varchar
|  property_mred | elementary_school_district | character varying | 50 | YES |  | varchar
|  property_mred | elevation | numeric |  | YES |  | numeric
|  property_mred | elevation_units | character varying | 10 | YES |  | varchar
|  property_mred | entry_level | numeric |  | YES |  | numeric
|  property_mred | entry_location | character varying | 50 | YES |  | varchar
|  property_mred | exclusions | character varying | 1024 | YES |  | varchar
|  property_mred | existing_lease_type | ARRAY |  | YES |  | _text
|  property_mred | expiration_date | date |  | YES |  | date
|  property_mred | exterior_features | ARRAY |  | YES |  | _text
|  property_mred | farm_credit_service_incl_yn | boolean |  | YES |  | bool
|  property_mred | farm_land_area_source | character varying | 50 | YES |  | varchar
|  property_mred | farm_land_area_units | character varying | 25 | YES |  | varchar
|  property_mred | fencing | ARRAY |  | YES |  | _text
|  property_mred | fha_eligibility | character varying | 25 | YES |  | varchar
|  property_mred | financial_data_source | ARRAY |  | YES |  | _text
|  property_mred | fireplace_features | ARRAY |  | YES |  | _text
|  property_mred | fireplaces_total | numeric |  | YES |  | numeric
|  property_mred | fireplace_yn | boolean |  | YES |  | bool
|  property_mred | flooring | ARRAY |  | YES |  | _text
|  property_mred | foundation_area | numeric |  | YES |  | numeric
|  property_mred | foundation_details | ARRAY |  | YES |  | _text
|  property_mred | frontage_length | character varying | 255 | YES |  | varchar
|  property_mred | frontage_type | ARRAY |  | YES |  | _text
|  property_mred | fuel_expense | numeric |  | YES |  | numeric
|  property_mred | furnished | character varying | 50 | YES |  | varchar
|  property_mred | furniture_replacement_expense | numeric |  | YES |  | numeric
|  property_mred | garage_spaces | numeric |  | YES |  | numeric
|  property_mred | garage_yn | boolean |  | YES |  | bool
|  property_mred | gardener_expense | numeric |  | YES |  | numeric
|  property_mred | grazing_permits_blm_yn | boolean |  | YES |  | bool
|  property_mred | grazing_permits_forest_service_yn | boolean |  | YES |  | bool
|  property_mred | grazing_permits_private_yn | boolean |  | YES |  | bool
|  property_mred | green_building_verification | jsonb |  | YES |  | jsonb
|  property_mred | green_building_verification_type | ARRAY |  | YES |  | _text
|  property_mred | green_energy_efficient | ARRAY |  | YES |  | _text
|  property_mred | green_energy_generation | ARRAY |  | YES |  | _text
|  property_mred | green_indoor_air_quality | ARRAY |  | YES |  | _text
|  property_mred | green_location | ARRAY |  | YES |  | _text
|  property_mred | green_sustainability | ARRAY |  | YES |  | _text
|  property_mred | green_verification_yn | boolean |  | YES |  | bool
|  property_mred | green_water_conservation | ARRAY |  | YES |  | _text
|  property_mred | gross_income | numeric |  | YES |  | numeric
|  property_mred | gross_living_area_ansi | numeric |  | YES |  | numeric
|  property_mred | gross_scheduled_income | numeric |  | YES |  | numeric
|  property_mred | habitable_residence_yn | boolean |  | YES |  | bool
|  property_mred | heating | ARRAY |  | YES |  | _text
|  property_mred | heating_yn | boolean |  | YES |  | bool
|  property_mred | high_school | character varying | 50 | YES |  | varchar
|  property_mred | high_school_district | character varying | 50 | YES |  | varchar
|  property_mred | history_transactional | jsonb |  | YES |  | jsonb
|  property_mred | home_warranty_yn | boolean |  | YES |  | bool
|  property_mred | horse_amenities | ARRAY |  | YES |  | _text
|  property_mred | horse_yn | boolean |  | YES |  | bool
|  property_mred | hours_days_of_operation | ARRAY |  | YES |  | _text
|  property_mred | hours_days_of_operation_description | character varying | 255 | YES |  | varchar
|  property_mred | inclusions | character varying | 1024 | YES |  | varchar
|  property_mred | income_includes | ARRAY |  | YES |  | _text
|  property_mred | insurance_expense | numeric |  | YES |  | numeric
|  property_mred | interior_features | ARRAY |  | YES |  | _text
|  property_mred | internet_address_display_yn | boolean |  | YES |  | bool
|  property_mred | internet_automated_valuation_display_yn | boolean |  | YES |  | bool
|  property_mred | internet_consumer_comment_yn | boolean |  | YES |  | bool
|  property_mred | internet_entire_listing_display_yn | boolean |  | YES |  | bool
|  property_mred | irrigation_source | ARRAY |  | YES |  | _text
|  property_mred | irrigation_water_rights_acres | numeric |  | YES |  | numeric
|  property_mred | irrigation_water_rights_yn | boolean |  | YES |  | bool
|  property_mred | labor_information | ARRAY |  | YES |  | _text
|  property_mred | land_lease_amount | numeric |  | YES |  | numeric
|  property_mred | land_lease_amount_frequency | character varying | 25 | YES |  | varchar
|  property_mred | land_lease_expiration_date | date |  | YES |  | date
|  property_mred | land_lease_yn | boolean |  | YES |  | bool
|  property_mred | latitude | numeric |  | YES |  | numeric
|  property_mred | laundry_features | ARRAY |  | YES |  | _text
|  property_mred | leasable_area | numeric |  | YES |  | numeric
|  property_mred | leasable_area_units | character varying | 25 | YES |  | varchar
|  property_mred | lease_amount | numeric |  | YES |  | numeric
|  property_mred | lease_amount_frequency | character varying | 25 | YES |  | varchar
|  property_mred | lease_assignable_yn | boolean |  | YES |  | bool
|  property_mred | lease_considered_yn | boolean |  | YES |  | bool
|  property_mred | lease_expiration | date |  | YES |  | date
|  property_mred | lease_renewal_compensation | ARRAY |  | YES |  | _text
|  property_mred | lease_renewal_option_yn | boolean |  | YES |  | bool
|  property_mred | lease_term | character varying | 25 | YES |  | varchar
|  property_mred | levels | ARRAY |  | YES |  | _text
|  property_mred | license1 | character varying | 25 | YES |  | varchar
|  property_mred | license2 | character varying | 25 | YES |  | varchar
|  property_mred | license3 | character varying | 25 | YES |  | varchar
|  property_mred | licenses_expense | numeric |  | YES |  | numeric
|  property_mred | list_agent | bigint |  | YES |  | int8
|  property_mred | list_agent_aor | character varying | 50 | YES |  | varchar
|  property_mred | list_agent_designation | ARRAY |  | YES |  | _text
|  property_mred | list_agent_direct_phone | character varying | 16 | YES |  | varchar
|  property_mred | list_agent_email | character varying | 80 | YES |  | varchar
|  property_mred | list_agent_fax | character varying | 16 | YES |  | varchar
|  property_mred | list_agent_first_name | character varying | 50 | YES |  | varchar
|  property_mred | list_agent_full_name | character varying | 150 | YES |  | varchar
|  property_mred | list_agent_home_phone | character varying | 16 | YES |  | varchar
|  property_mred | list_agent_key | character varying | 255 | YES |  | varchar
|  property_mred | list_agent_last_name | character varying | 50 | YES |  | varchar
|  property_mred | list_agent_middle_name | character varying | 50 | YES |  | varchar
|  property_mred | list_agent_mls_id | character varying | 25 | YES |  | varchar
|  property_mred | list_agent_mobile_phone | character varying | 16 | YES |  | varchar
|  property_mred | list_agent_name_prefix | character varying | 10 | YES |  | varchar
|  property_mred | list_agent_name_suffix | character varying | 10 | YES |  | varchar
|  property_mred | list_agent_national_association_id | character varying | 25 | YES |  | varchar
|  property_mred | list_agent_office_phone | character varying | 16 | YES |  | varchar
|  property_mred | list_agent_office_phone_ext | character varying | 10 | YES |  | varchar
|  property_mred | list_agent_pager | character varying | 16 | YES |  | varchar
|  property_mred | list_agent_preferred_phone | character varying | 16 | YES |  | varchar
|  property_mred | list_agent_preferred_phone_ext | character varying | 10 | YES |  | varchar
|  property_mred | list_agent_state_license | character varying | 50 | YES |  | varchar
|  property_mred | list_agent_toll_free_phone | character varying | 16 | YES |  | varchar
|  property_mred | list_agent_url | character varying | 8000 | YES |  | varchar
|  property_mred | list_agent_voice_mail | character varying | 16 | YES |  | varchar
|  property_mred | list_agent_voice_mail_ext | character varying | 10 | YES |  | varchar
|  property_mred | list_aor | character varying | 50 | YES |  | varchar
|  property_mred | listing_agreement | character varying | 50 | YES |  | varchar
|  property_mred | listing_contract_date | date |  | YES |  | date
|  property_mred | listing_id | character varying | 255 | YES |  | varchar
|  property_mred | listing_key | character varying | 255 | YES |  | varchar
|  property_mred | listing_service | character varying | 25 | YES |  | varchar
|  property_mred | listing_terms | ARRAY |  | YES |  | _text
|  property_mred | listing_url | character varying | 8000 | YES |  | varchar
|  property_mred | listing_url_description | character varying | 30 | YES |  | varchar
|  property_mred | list_office | bigint |  | YES |  | int8
|  property_mred | list_office_aor | character varying | 50 | YES |  | varchar
|  property_mred | list_office_email | character varying | 80 | YES |  | varchar
|  property_mred | list_office_fax | character varying | 16 | YES |  | varchar
|  property_mred | list_office_key | character varying | 255 | YES |  | varchar
|  property_mred | list_office_mls_id | character varying | 25 | YES |  | varchar
|  property_mred | list_office_name | character varying | 255 | YES |  | varchar
|  property_mred | list_office_national_association_id | character varying | 25 | YES |  | varchar
|  property_mred | list_office_phone | character varying | 16 | YES |  | varchar
|  property_mred | list_office_phone_ext | character varying | 10 | YES |  | varchar
|  property_mred | list_office_url | character varying | 8000 | YES |  | varchar
|  property_mred | list_price | numeric |  | YES |  | numeric
|  property_mred | list_price_low | numeric |  | YES |  | numeric
|  property_mred | list_team | bigint |  | YES |  | int8
|  property_mred | list_team_key | character varying | 255 | YES |  | varchar
|  property_mred | list_team_name | character varying | 50 | YES |  | varchar
|  property_mred | living_area | numeric |  | YES |  | numeric
|  property_mred | living_area_source | character varying | 50 | YES |  | varchar
|  property_mred | living_area_units | character varying | 25 | YES |  | varchar
|  property_mred | lock_box_location | character varying | 255 | YES |  | varchar
|  property_mred | lock_box_serial_number | character varying | 25 | YES |  | varchar
|  property_mred | lock_box_type | ARRAY |  | YES |  | _text
|  property_mred | longitude | numeric |  | YES |  | numeric
|  property_mred | lot_dimensions_source | character varying | 50 | YES |  | varchar
|  property_mred | lot_features | ARRAY |  | YES |  | _text
|  property_mred | lot_size_acres | numeric |  | YES |  | numeric
|  property_mred | lot_size_area | numeric |  | YES |  | numeric
|  property_mred | lot_size_dimensions | character varying | 150 | YES |  | varchar
|  property_mred | lot_size_source | character varying | 50 | YES |  | varchar
|  property_mred | lot_size_square_feet | numeric |  | YES |  | numeric
|  property_mred | lot_size_units | character varying | 25 | YES |  | varchar
|  property_mred | main_level_bathrooms | numeric |  | YES |  | numeric
|  property_mred | main_level_bedrooms | numeric |  | YES |  | numeric
|  property_mred | maintenance_expense | numeric |  | YES |  | numeric
|  property_mred | major_change_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  property_mred | major_change_type | character varying | 255 | YES |  | varchar
|  property_mred | make | character varying | 50 | YES |  | varchar
|  property_mred | manager_expense | numeric |  | YES |  | numeric
|  property_mred | map_coordinate | character varying | 25 | YES |  | varchar
|  property_mred | map_coordinate_source | character varying | 25 | YES |  | varchar
|  property_mred | map_url | character varying | 8000 | YES |  | varchar
|  property_mred | media | jsonb |  | YES |  | jsonb
|  property_mred | middle_or_junior_school | character varying | 50 | YES |  | varchar
|  property_mred | middle_or_junior_school_district | character varying | 50 | YES |  | varchar
|  property_mred | mls_area_major | character varying | 50 | YES |  | varchar
|  property_mred | mls_area_minor | character varying | 50 | YES |  | varchar
|  property_mred | mls_status | character varying | 50 | YES |  | varchar
|  property_mred | mobile_dim_units | character varying | 25 | YES |  | varchar
|  property_mred | mobile_home_remains_yn | boolean |  | YES |  | bool
|  property_mred | mobile_length | numeric |  | YES |  | numeric
|  property_mred | mobile_width | numeric |  | YES |  | numeric
|  property_mred | model | character varying | 50 | YES |  | varchar
|  property_mred | modification_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  property_mred | net_operating_income | numeric |  | YES |  | numeric
|  property_mred | new_construction_yn | boolean |  | YES |  | bool
|  property_mred | new_taxes_expense | numeric |  | YES |  | numeric
|  property_mred | number_of_buildings | numeric |  | YES |  | numeric
|  property_mred | number_of_full_time_employees | numeric |  | YES |  | numeric
|  property_mred | number_of_lots | numeric |  | YES |  | numeric
|  property_mred | number_of_pads | numeric |  | YES |  | numeric
|  property_mred | number_of_part_time_employees | numeric |  | YES |  | numeric
|  property_mred | number_of_separate_electric_meters | numeric |  | YES |  | numeric
|  property_mred | number_of_separate_gas_meters | numeric |  | YES |  | numeric
|  property_mred | number_of_separate_water_meters | numeric |  | YES |  | numeric
|  property_mred | number_of_units_in_community | numeric |  | YES |  | numeric
|  property_mred | number_of_units_leased | numeric |  | YES |  | numeric
|  property_mred | number_of_units_mo_mo | numeric |  | YES |  | numeric
|  property_mred | number_of_units_total | numeric |  | YES |  | numeric
|  property_mred | number_of_units_vacant | numeric |  | YES |  | numeric
|  property_mred | occupant_name | character varying | 50 | YES |  | varchar
|  property_mred | occupant_phone | character varying | 16 | YES |  | varchar
|  property_mred | occupant_type | character varying | 50 | YES |  | varchar
|  property_mred | off_market_date | date |  | YES |  | date
|  property_mred | off_market_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  property_mred | on_market_date | date |  | YES |  | date
|  property_mred | on_market_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  property_mred | open_house | jsonb |  | YES |  | jsonb
|  property_mred | open_house_modification_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  property_mred | open_parking_spaces | numeric |  | YES |  | numeric
|  property_mred | open_parking_yn | boolean |  | YES |  | bool
|  property_mred | operating_expense | numeric |  | YES |  | numeric
|  property_mred | operating_expense_includes | ARRAY |  | YES |  | _text
|  property_mred | original_entry_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  property_mred | original_list_price | numeric |  | YES |  | numeric
|  property_mred | originating_system | bigint |  | YES |  | int8
|  property_mred | originating_system_id | character varying | 25 | YES |  | varchar
|  property_mred | originating_system_key | character varying | 255 | YES |  | varchar
|  property_mred | originating_system_name | character varying | 255 | YES |  | varchar
|  property_mred | other_equipment | ARRAY |  | YES |  | _text
|  property_mred | other_expense | numeric |  | YES |  | numeric
|  property_mred | other_parking | character varying | 1024 | YES |  | varchar
|  property_mred | other_structures | ARRAY |  | YES |  | _text
|  property_mred | owner_name | character varying | 50 | YES |  | varchar
|  property_mred | owner_pays | ARRAY |  | YES |  | _text
|  property_mred | owner_phone | character varying | 16 | YES |  | varchar
|  property_mred | ownership | character varying | 1024 | YES |  | varchar
|  property_mred | ownership_type | character varying | 50 | YES |  | varchar
|  property_mred | parcel_number | character varying | 50 | YES |  | varchar
|  property_mred | parking_features | ARRAY |  | YES |  | _text
|  property_mred | parking_total | numeric |  | YES |  | numeric
|  property_mred | park_manager_name | character varying | 50 | YES |  | varchar
|  property_mred | park_manager_phone | character varying | 16 | YES |  | varchar
|  property_mred | park_name | character varying | 50 | YES |  | varchar
|  property_mred | pasture_area | numeric |  | YES |  | numeric
|  property_mred | patio_and_porch_features | ARRAY |  | YES |  | _text
|  property_mred | pending_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  property_mred | pest_control_expense | numeric |  | YES |  | numeric
|  property_mred | pets_allowed | ARRAY |  | YES |  | _text
|  property_mred | photos_change_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  property_mred | photos_count | numeric |  | YES |  | numeric
|  property_mred | pool_expense | numeric |  | YES |  | numeric
|  property_mred | pool_features | ARRAY |  | YES |  | _text
|  property_mred | pool_private_yn | boolean |  | YES |  | bool
|  property_mred | possession | ARRAY |  | YES |  | _text
|  property_mred | possible_use | ARRAY |  | YES |  | _text
|  property_mred | postal_city | character varying | 50 | YES |  | varchar
|  property_mred | postal_code | character varying | 10 | YES |  | varchar
|  property_mred | postal_code_plus4 | character varying | 4 | YES |  | varchar
|  property_mred | power_production | jsonb |  | YES |  | jsonb
|  property_mred | power_production_type | ARRAY |  | YES |  | _text
|  property_mred | power_production_yn | boolean |  | YES |  | bool
|  property_mred | previous_list_price | numeric |  | YES |  | numeric
|  property_mred | price_change_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  property_mred | private_office_remarks | character varying | 4000 | YES |  | varchar
|  property_mred | private_remarks | character varying | 4000 | YES |  | varchar
|  property_mred | professional_management_expense | numeric |  | YES |  | numeric
|  property_mred | property_attached_yn | boolean |  | YES |  | bool
|  property_mred | property_condition | ARRAY |  | YES |  | _text
|  property_mred | property_sub_type | character varying | 50 | YES |  | varchar
|  property_mred | property_time_zone_name | character varying | 150 | YES |  | varchar
|  property_mred | property_time_zone_observes_dst_yn | boolean |  | YES |  | bool
|  property_mred | property_time_zone_standard_offset | numeric |  | YES |  | numeric
|  property_mred | property_type | character varying | 50 | YES |  | varchar
|  property_mred | public_remarks | character varying | 4000 | YES |  | varchar
|  property_mred | public_survey_range | character varying | 20 | YES |  | varchar
|  property_mred | public_survey_section | character varying | 20 | YES |  | varchar
|  property_mred | public_survey_township | character varying | 20 | YES |  | varchar
|  property_mred | purchase_contract_date | date |  | YES |  | date
|  property_mred | range_area | numeric |  | YES |  | numeric
|  property_mred | rent_control_yn | boolean |  | YES |  | bool
|  property_mred | rent_includes | ARRAY |  | YES |  | _text
|  property_mred | road_frontage_type | ARRAY |  | YES |  | _text
|  property_mred | road_responsibility | ARRAY |  | YES |  | _text
|  property_mred | road_surface_type | ARRAY |  | YES |  | _text
|  property_mred | roof | ARRAY |  | YES |  | _text
|  property_mred | rooms | jsonb |  | YES |  | jsonb
|  property_mred | rooms_total | numeric |  | YES |  | numeric
|  property_mred | room_type | ARRAY |  | YES |  | _text
|  property_mred | rv_parking_dimensions | character varying | 50 | YES |  | varchar
|  property_mred | seating_capacity | numeric |  | YES |  | numeric
|  property_mred | security_features | ARRAY |  | YES |  | _text
|  property_mred | senior_community_yn | boolean |  | YES |  | bool
|  property_mred | serial_u | character varying | 25 | YES |  | varchar
|  property_mred | serial_x | character varying | 25 | YES |  | varchar
|  property_mred | serial_xx | character varying | 25 | YES |  | varchar
|  property_mred | sewer | ARRAY |  | YES |  | _text
|  property_mred | showing_advance_notice | numeric |  | YES |  | numeric
|  property_mred | showing_attended_yn | boolean |  | YES |  | bool
|  property_mred | showing_considerations | ARRAY |  | YES |  | _text
|  property_mred | showing_contact_name | character varying | 40 | YES |  | varchar
|  property_mred | showing_contact_phone | character varying | 16 | YES |  | varchar
|  property_mred | showing_contact_phone_ext | character varying | 10 | YES |  | varchar
|  property_mred | showing_contact_type | ARRAY |  | YES |  | _text
|  property_mred | showing_days | ARRAY |  | YES |  | _text
|  property_mred | showing_end_time | timestamp with time zone |  | YES |  | timestamptz
|  property_mred | showing_instructions | character varying | 4000 | YES |  | varchar
|  property_mred | showing_requirements | ARRAY |  | YES |  | _text
|  property_mred | showing_service_name | character varying | 50 | YES |  | varchar
|  property_mred | showing_start_time | timestamp with time zone |  | YES |  | timestamptz
|  property_mred | sign_on_property_yn | boolean |  | YES |  | bool
|  property_mred | simple_days_on_market | numeric |  | YES |  | numeric
|  property_mred | skirt | ARRAY |  | YES |  | _text
|  property_mred | social_media | jsonb |  | YES |  | jsonb
|  property_mred | source_system | bigint |  | YES |  | int8
|  property_mred | source_system_id | character varying | 25 | YES |  | varchar
|  property_mred | source_system_key | character varying | 255 | YES |  | varchar
|  property_mred | source_system_name | character varying | 255 | YES |  | varchar
|  property_mred | spa_features | ARRAY |  | YES |  | _text
|  property_mred | spa_yn | boolean |  | YES |  | bool
|  property_mred | special_licenses | ARRAY |  | YES |  | _text
|  property_mred | special_listing_conditions | ARRAY |  | YES |  | _text
|  property_mred | standard_status | character varying | 25 | YES |  | varchar
|  property_mred | start_showing_date | date |  | YES |  | date
|  property_mred | state_or_province | character varying | 2 | YES |  | varchar
|  property_mred | state_region | character varying | 150 | YES |  | varchar
|  property_mred | status_change_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  property_mred | stories | numeric |  | YES |  | numeric
|  property_mred | stories_total | numeric |  | YES |  | numeric
|  property_mred | street_additional_info | character varying | 50 | YES |  | varchar
|  property_mred | street_dir_prefix | character varying | 15 | YES |  | varchar
|  property_mred | street_dir_suffix | character varying | 15 | YES |  | varchar
|  property_mred | street_name | character varying | 50 | YES |  | varchar
|  property_mred | street_number | character varying | 25 | YES |  | varchar
|  property_mred | street_number_numeric | numeric |  | YES |  | numeric
|  property_mred | street_suffix | character varying | 25 | YES |  | varchar
|  property_mred | street_suffix_modifier | character varying | 25 | YES |  | varchar
|  property_mred | structure_type | ARRAY |  | YES |  | _text
|  property_mred | sub_agency_compensation | character varying | 25 | YES |  | varchar
|  property_mred | sub_agency_compensation_type | character varying | 25 | YES |  | varchar
|  property_mred | subdivision_name | character varying | 50 | YES |  | varchar
|  property_mred | supplies_expense | numeric |  | YES |  | numeric
|  property_mred | syndicate_to | ARRAY |  | YES |  | _text
|  property_mred | syndication_remarks | character varying | 4000 | YES |  | varchar
|  property_mred | tax_annual_amount | numeric |  | YES |  | numeric
|  property_mred | tax_annual_amount_per_living_area_unit | numeric |  | YES |  | numeric
|  property_mred | tax_annual_amount_per_square_foot | numeric |  | YES |  | numeric
|  property_mred | tax_assessed_value | numeric |  | YES |  | numeric
|  property_mred | tax_block | character varying | 25 | YES |  | varchar
|  property_mred | tax_book_number | character varying | 25 | YES |  | varchar
|  property_mred | tax_legal_description | character varying | 6000 | YES |  | varchar
|  property_mred | tax_lot | character varying | 25 | YES |  | varchar
|  property_mred | tax_map_number | character varying | 25 | YES |  | varchar
|  property_mred | tax_other_annual_assessment_amount | numeric |  | YES |  | numeric
|  property_mred | tax_parcel_letter | character varying | 25 | YES |  | varchar
|  property_mred | tax_status_current | ARRAY |  | YES |  | _text
|  property_mred | tax_tract | character varying | 25 | YES |  | varchar
|  property_mred | tax_year | numeric |  | YES |  | numeric
|  property_mred | tenant_pays | ARRAY |  | YES |  | _text
|  property_mred | topography | character varying | 255 | YES |  | varchar
|  property_mred | total_actual_rent | numeric |  | YES |  | numeric
|  property_mred | township | character varying | 50 | YES |  | varchar
|  property_mred | transaction_broker_compensation | character varying | 25 | YES |  | varchar
|  property_mred | transaction_broker_compensation_type | character varying | 25 | YES |  | varchar
|  property_mred | trash_expense | numeric |  | YES |  | numeric
|  property_mred | unit_number | character varying | 25 | YES |  | varchar
|  property_mred | units_furnished | character varying | 25 | YES |  | varchar
|  property_mred | unit_types | jsonb |  | YES |  | jsonb
|  property_mred | unit_type_type | ARRAY |  | YES |  | _text
|  property_mred | universal_property_id | character varying | 128 | YES |  | varchar
|  property_mred | universal_property_sub_id | character varying | 128 | YES |  | varchar
|  property_mred | unparsed_address | character varying | 255 | YES |  | varchar
|  property_mred | utilities | ARRAY |  | YES |  | _text
|  property_mred | vacancy_allowance | numeric |  | YES |  | numeric
|  property_mred | vacancy_allowance_rate | numeric |  | YES |  | numeric
|  property_mred | vegetation | ARRAY |  | YES |  | _text
|  property_mred | videos_change_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  property_mred | videos_count | numeric |  | YES |  | numeric
|  property_mred | view | ARRAY |  | YES |  | _text
|  property_mred | view_yn | boolean |  | YES |  | bool
|  property_mred | virtual_tour_url_branded | character varying | 8000 | YES |  | varchar
|  property_mred | virtual_tour_url_unbranded | character varying | 8000 | YES |  | varchar
|  property_mred | walk_score | numeric |  | YES |  | numeric
|  property_mred | water_body_name | character varying | 50 | YES |  | varchar
|  property_mred | waterfront_features | ARRAY |  | YES |  | _text
|  property_mred | waterfront_yn | boolean |  | YES |  | bool
|  property_mred | water_sewer_expense | numeric |  | YES |  | numeric
|  property_mred | water_source | ARRAY |  | YES |  | _text
|  property_mred | window_features | ARRAY |  | YES |  | _text
|  property_mred | withdrawn_date | date |  | YES |  | date
|  property_mred | wooded_area | numeric |  | YES |  | numeric
|  property_mred | workmans_compensation_expense | numeric |  | YES |  | numeric
|  property_mred | year_built | numeric |  | YES |  | numeric
|  property_mred | year_built_details | character varying | 1024 | YES |  | varchar
|  property_mred | year_built_effective | numeric |  | YES |  | numeric
|  property_mred | year_built_source | character varying | 60 | YES |  | varchar
|  property_mred | year_established | numeric |  | YES |  | numeric
|  property_mred | years_current_owner | numeric |  | YES |  | numeric
|  property_mred | zoning | character varying | 25 | YES |  | varchar
|  property_mred | zoning_description | character varying | 255 | YES |  | varchar
|  property_mred | description_embedding | USER-DEFINED |  | YES |  | vector
|  property_mred | created_at | timestamp with time zone |  | YES | now() | timestamptz
|  property_mred | updated_at | timestamp with time zone |  | YES | now() | timestamptz
|  property_ntreis | id | bigint |  | NO | nextval('property_id_seq'::regclass) | int8
|  property_ntreis | mls_id | integer |  | NO |  | int4
|  property_ntreis | above_grade_finished_area | numeric |  | YES |  | numeric
|  property_ntreis | above_grade_finished_area_source | character varying | 50 | YES |  | varchar
|  property_ntreis | above_grade_finished_area_units | character varying | 25 | YES |  | varchar
|  property_ntreis | above_grade_unfinished_area | numeric |  | YES |  | numeric
|  property_ntreis | above_grade_unfinished_area_source | character varying | 50 | YES |  | varchar
|  property_ntreis | above_grade_unfinished_area_units | character varying | 25 | YES |  | varchar
|  property_ntreis | access_code | character varying | 25 | YES |  | varchar
|  property_ntreis | accessibility_features | ARRAY |  | YES |  | _text
|  property_ntreis | activation_date | date |  | YES |  | date
|  property_ntreis | additional_parcels_description | character varying | 255 | YES |  | varchar
|  property_ntreis | additional_parcels_yn | boolean |  | YES |  | bool
|  property_ntreis | anchors_co_tenants | character varying | 1024 | YES |  | varchar
|  property_ntreis | appliances | ARRAY |  | YES |  | _text
|  property_ntreis | architectural_style | ARRAY |  | YES |  | _text
|  property_ntreis | association_amenities | ARRAY |  | YES |  | _text
|  property_ntreis | association_fee | numeric |  | YES |  | numeric
|  property_ntreis | association_fee2 | numeric |  | YES |  | numeric
|  property_ntreis | association_fee2_frequency | character varying | 25 | YES |  | varchar
|  property_ntreis | association_fee_frequency | character varying | 25 | YES |  | varchar
|  property_ntreis | association_fee_includes | ARRAY |  | YES |  | _text
|  property_ntreis | association_name | character varying | 50 | YES |  | varchar
|  property_ntreis | association_name2 | character varying | 50 | YES |  | varchar
|  property_ntreis | association_phone | character varying | 16 | YES |  | varchar
|  property_ntreis | association_phone2 | character varying | 16 | YES |  | varchar
|  property_ntreis | association_yn | boolean |  | YES |  | bool
|  property_ntreis | attached_garage_yn | boolean |  | YES |  | bool
|  property_ntreis | attribution_contact | character varying | 80 | YES |  | varchar
|  property_ntreis | availability_date | date |  | YES |  | date
|  property_ntreis | available_lease_type | ARRAY |  | YES |  | _text
|  property_ntreis | back_on_market_date | date |  | YES |  | date
|  property_ntreis | basement | ARRAY |  | YES |  | _text
|  property_ntreis | basement_yn | boolean |  | YES |  | bool
|  property_ntreis | bathrooms_full | numeric |  | YES |  | numeric
|  property_ntreis | bathrooms_half | numeric |  | YES |  | numeric
|  property_ntreis | bathrooms_one_quarter | numeric |  | YES |  | numeric
|  property_ntreis | bathrooms_partial | numeric |  | YES |  | numeric
|  property_ntreis | bathrooms_three_quarter | numeric |  | YES |  | numeric
|  property_ntreis | bathrooms_total_integer | numeric |  | YES |  | numeric
|  property_ntreis | bedrooms_possible | numeric |  | YES |  | numeric
|  property_ntreis | bedrooms_total | numeric |  | YES |  | numeric
|  property_ntreis | below_grade_finished_area | numeric |  | YES |  | numeric
|  property_ntreis | below_grade_finished_area_source | character varying | 50 | YES |  | varchar
|  property_ntreis | below_grade_finished_area_units | character varying | 25 | YES |  | varchar
|  property_ntreis | below_grade_unfinished_area | numeric |  | YES |  | numeric
|  property_ntreis | below_grade_unfinished_area_source | character varying | 50 | YES |  | varchar
|  property_ntreis | below_grade_unfinished_area_units | character varying | 25 | YES |  | varchar
|  property_ntreis | body_type | ARRAY |  | YES |  | _text
|  property_ntreis | builder_model | character varying | 50 | YES |  | varchar
|  property_ntreis | builder_name | character varying | 50 | YES |  | varchar
|  property_ntreis | building_area_source | character varying | 50 | YES |  | varchar
|  property_ntreis | building_area_total | numeric |  | YES |  | numeric
|  property_ntreis | building_area_units | character varying | 25 | YES |  | varchar
|  property_ntreis | building_features | ARRAY |  | YES |  | _text
|  property_ntreis | building_name | character varying | 50 | YES |  | varchar
|  property_ntreis | business_name | character varying | 255 | YES |  | varchar
|  property_ntreis | business_type | ARRAY |  | YES |  | _text
|  property_ntreis | buyer_agent | bigint |  | YES |  | int8
|  property_ntreis | buyer_agent_aor | character varying | 50 | YES |  | varchar
|  property_ntreis | buyer_agent_designation | ARRAY |  | YES |  | _text
|  property_ntreis | buyer_agent_direct_phone | character varying | 16 | YES |  | varchar
|  property_ntreis | buyer_agent_email | character varying | 80 | YES |  | varchar
|  property_ntreis | buyer_agent_fax | character varying | 16 | YES |  | varchar
|  property_ntreis | buyer_agent_first_name | character varying | 50 | YES |  | varchar
|  property_ntreis | buyer_agent_full_name | character varying | 150 | YES |  | varchar
|  property_ntreis | buyer_agent_home_phone | character varying | 16 | YES |  | varchar
|  property_ntreis | buyer_agent_key | character varying | 255 | YES |  | varchar
|  property_ntreis | buyer_agent_last_name | character varying | 50 | YES |  | varchar
|  property_ntreis | buyer_agent_middle_name | character varying | 50 | YES |  | varchar
|  property_ntreis | buyer_agent_mls_id | character varying | 25 | YES |  | varchar
|  property_ntreis | buyer_agent_mobile_phone | character varying | 16 | YES |  | varchar
|  property_ntreis | buyer_agent_name_prefix | character varying | 10 | YES |  | varchar
|  property_ntreis | buyer_agent_name_suffix | character varying | 10 | YES |  | varchar
|  property_ntreis | buyer_agent_national_association_id | character varying | 25 | YES |  | varchar
|  property_ntreis | buyer_agent_office_phone | character varying | 16 | YES |  | varchar
|  property_ntreis | buyer_agent_office_phone_ext | character varying | 10 | YES |  | varchar
|  property_ntreis | buyer_agent_pager | character varying | 16 | YES |  | varchar
|  property_ntreis | buyer_agent_preferred_phone | character varying | 16 | YES |  | varchar
|  property_ntreis | buyer_agent_preferred_phone_ext | character varying | 10 | YES |  | varchar
|  property_ntreis | buyer_agent_state_license | character varying | 50 | YES |  | varchar
|  property_ntreis | buyer_agent_toll_free_phone | character varying | 16 | YES |  | varchar
|  property_ntreis | buyer_agent_url | character varying | 8000 | YES |  | varchar
|  property_ntreis | buyer_agent_voice_mail | character varying | 16 | YES |  | varchar
|  property_ntreis | buyer_agent_voice_mail_ext | character varying | 10 | YES |  | varchar
|  property_ntreis | buyer_brokerage_compensation | character varying | 25 | YES |  | varchar
|  property_ntreis | buyer_brokerage_compensation_type | character varying | 25 | YES |  | varchar
|  property_ntreis | buyer_financing | ARRAY |  | YES |  | _text
|  property_ntreis | buyer_office | bigint |  | YES |  | int8
|  property_ntreis | buyer_office_aor | character varying | 50 | YES |  | varchar
|  property_ntreis | buyer_office_email | character varying | 80 | YES |  | varchar
|  property_ntreis | buyer_office_fax | character varying | 16 | YES |  | varchar
|  property_ntreis | buyer_office_key | character varying | 255 | YES |  | varchar
|  property_ntreis | buyer_office_mls_id | character varying | 25 | YES |  | varchar
|  property_ntreis | buyer_office_name | character varying | 255 | YES |  | varchar
|  property_ntreis | buyer_office_national_association_id | character varying | 25 | YES |  | varchar
|  property_ntreis | buyer_office_phone | character varying | 16 | YES |  | varchar
|  property_ntreis | buyer_office_phone_ext | character varying | 10 | YES |  | varchar
|  property_ntreis | buyer_office_url | character varying | 8000 | YES |  | varchar
|  property_ntreis | buyer_team | bigint |  | YES |  | int8
|  property_ntreis | buyer_team_key | character varying | 255 | YES |  | varchar
|  property_ntreis | buyer_team_name | character varying | 50 | YES |  | varchar
|  property_ntreis | cable_tv_expense | numeric |  | YES |  | numeric
|  property_ntreis | cancellation_date | date |  | YES |  | date
|  property_ntreis | cap_rate | numeric |  | YES |  | numeric
|  property_ntreis | carport_spaces | numeric |  | YES |  | numeric
|  property_ntreis | carport_yn | boolean |  | YES |  | bool
|  property_ntreis | carrier_route | character varying | 9 | YES |  | varchar
|  property_ntreis | city | character varying | 50 | YES |  | varchar
|  property_ntreis | city_region | character varying | 150 | YES |  | varchar
|  property_ntreis | close_date | date |  | YES |  | date
|  property_ntreis | close_price | numeric |  | YES |  | numeric
|  property_ntreis | co_buyer_agent | bigint |  | YES |  | int8
|  property_ntreis | co_buyer_agent_aor | character varying | 50 | YES |  | varchar
|  property_ntreis | co_buyer_agent_designation | ARRAY |  | YES |  | _text
|  property_ntreis | co_buyer_agent_direct_phone | character varying | 16 | YES |  | varchar
|  property_ntreis | co_buyer_agent_email | character varying | 80 | YES |  | varchar
|  property_ntreis | co_buyer_agent_fax | character varying | 16 | YES |  | varchar
|  property_ntreis | co_buyer_agent_first_name | character varying | 50 | YES |  | varchar
|  property_ntreis | co_buyer_agent_full_name | character varying | 150 | YES |  | varchar
|  property_ntreis | co_buyer_agent_home_phone | character varying | 16 | YES |  | varchar
|  property_ntreis | co_buyer_agent_key | character varying | 255 | YES |  | varchar
|  property_ntreis | co_buyer_agent_last_name | character varying | 50 | YES |  | varchar
|  property_ntreis | co_buyer_agent_middle_name | character varying | 50 | YES |  | varchar
|  property_ntreis | co_buyer_agent_mls_id | character varying | 25 | YES |  | varchar
|  property_ntreis | co_buyer_agent_mobile_phone | character varying | 16 | YES |  | varchar
|  property_ntreis | co_buyer_agent_name_prefix | character varying | 10 | YES |  | varchar
|  property_ntreis | co_buyer_agent_name_suffix | character varying | 10 | YES |  | varchar
|  property_ntreis | co_buyer_agent_national_association_id | character varying | 25 | YES |  | varchar
|  property_ntreis | co_buyer_agent_office_phone | character varying | 16 | YES |  | varchar
|  property_ntreis | co_buyer_agent_office_phone_ext | character varying | 10 | YES |  | varchar
|  property_ntreis | co_buyer_agent_pager | character varying | 16 | YES |  | varchar
|  property_ntreis | co_buyer_agent_preferred_phone | character varying | 16 | YES |  | varchar
|  property_ntreis | co_buyer_agent_preferred_phone_ext | character varying | 10 | YES |  | varchar
|  property_ntreis | co_buyer_agent_state_license | character varying | 50 | YES |  | varchar
|  property_ntreis | co_buyer_agent_toll_free_phone | character varying | 16 | YES |  | varchar
|  property_ntreis | co_buyer_agent_url | character varying | 8000 | YES |  | varchar
|  property_ntreis | co_buyer_agent_voice_mail | character varying | 16 | YES |  | varchar
|  property_ntreis | co_buyer_agent_voice_mail_ext | character varying | 10 | YES |  | varchar
|  property_ntreis | co_buyer_office | bigint |  | YES |  | int8
|  property_ntreis | co_buyer_office_aor | character varying | 50 | YES |  | varchar
|  property_ntreis | co_buyer_office_email | character varying | 80 | YES |  | varchar
|  property_ntreis | co_buyer_office_fax | character varying | 16 | YES |  | varchar
|  property_ntreis | co_buyer_office_key | character varying | 255 | YES |  | varchar
|  property_ntreis | co_buyer_office_mls_id | character varying | 25 | YES |  | varchar
|  property_ntreis | co_buyer_office_name | character varying | 255 | YES |  | varchar
|  property_ntreis | co_buyer_office_national_association_id | character varying | 25 | YES |  | varchar
|  property_ntreis | co_buyer_office_phone | character varying | 16 | YES |  | varchar
|  property_ntreis | co_buyer_office_phone_ext | character varying | 10 | YES |  | varchar
|  property_ntreis | co_buyer_office_url | character varying | 8000 | YES |  | varchar
|  property_ntreis | co_list_agent | bigint |  | YES |  | int8
|  property_ntreis | co_list_agent_aor | character varying | 50 | YES |  | varchar
|  property_ntreis | co_list_agent_designation | ARRAY |  | YES |  | _text
|  property_ntreis | co_list_agent_direct_phone | character varying | 16 | YES |  | varchar
|  property_ntreis | co_list_agent_email | character varying | 80 | YES |  | varchar
|  property_ntreis | co_list_agent_fax | character varying | 16 | YES |  | varchar
|  property_ntreis | co_list_agent_first_name | character varying | 50 | YES |  | varchar
|  property_ntreis | co_list_agent_full_name | character varying | 150 | YES |  | varchar
|  property_ntreis | co_list_agent_home_phone | character varying | 16 | YES |  | varchar
|  property_ntreis | co_list_agent_key | character varying | 255 | YES |  | varchar
|  property_ntreis | co_list_agent_last_name | character varying | 50 | YES |  | varchar
|  property_ntreis | co_list_agent_middle_name | character varying | 50 | YES |  | varchar
|  property_ntreis | co_list_agent_mls_id | character varying | 25 | YES |  | varchar
|  property_ntreis | co_list_agent_mobile_phone | character varying | 16 | YES |  | varchar
|  property_ntreis | co_list_agent_name_prefix | character varying | 10 | YES |  | varchar
|  property_ntreis | co_list_agent_name_suffix | character varying | 10 | YES |  | varchar
|  property_ntreis | co_list_agent_national_association_id | character varying | 25 | YES |  | varchar
|  property_ntreis | co_list_agent_office_phone | character varying | 16 | YES |  | varchar
|  property_ntreis | co_list_agent_office_phone_ext | character varying | 10 | YES |  | varchar
|  property_ntreis | co_list_agent_pager | character varying | 16 | YES |  | varchar
|  property_ntreis | co_list_agent_preferred_phone | character varying | 16 | YES |  | varchar
|  property_ntreis | co_list_agent_preferred_phone_ext | character varying | 10 | YES |  | varchar
|  property_ntreis | co_list_agent_state_license | character varying | 50 | YES |  | varchar
|  property_ntreis | co_list_agent_toll_free_phone | character varying | 16 | YES |  | varchar
|  property_ntreis | co_list_agent_url | character varying | 8000 | YES |  | varchar
|  property_ntreis | co_list_agent_voice_mail | character varying | 16 | YES |  | varchar
|  property_ntreis | co_list_agent_voice_mail_ext | character varying | 10 | YES |  | varchar
|  property_ntreis | co_list_office | bigint |  | YES |  | int8
|  property_ntreis | co_list_office_aor | character varying | 50 | YES |  | varchar
|  property_ntreis | co_list_office_email | character varying | 80 | YES |  | varchar
|  property_ntreis | co_list_office_fax | character varying | 16 | YES |  | varchar
|  property_ntreis | co_list_office_key | character varying | 255 | YES |  | varchar
|  property_ntreis | co_list_office_mls_id | character varying | 25 | YES |  | varchar
|  property_ntreis | co_list_office_name | character varying | 255 | YES |  | varchar
|  property_ntreis | co_list_office_national_association_id | character varying | 25 | YES |  | varchar
|  property_ntreis | co_list_office_phone | character varying | 16 | YES |  | varchar
|  property_ntreis | co_list_office_phone_ext | character varying | 10 | YES |  | varchar
|  property_ntreis | co_list_office_url | character varying | 8000 | YES |  | varchar
|  property_ntreis | common_interest | character varying | 25 | YES |  | varchar
|  property_ntreis | common_walls | ARRAY |  | YES |  | _text
|  property_ntreis | community_features | ARRAY |  | YES |  | _text
|  property_ntreis | compensation_comments | character varying | 255 | YES |  | varchar
|  property_ntreis | comp_sale_yn | boolean |  | YES |  | bool
|  property_ntreis | concessions | character varying | 25 | YES |  | varchar
|  property_ntreis | concessions_amount | numeric |  | YES |  | numeric
|  property_ntreis | concessions_comments | character varying | 200 | YES |  | varchar
|  property_ntreis | construction_materials | ARRAY |  | YES |  | _text
|  property_ntreis | continent_region | character varying | 150 | YES |  | varchar
|  property_ntreis | contingency | character varying | 1024 | YES |  | varchar
|  property_ntreis | contingent_date | date |  | YES |  | date
|  property_ntreis | contract_status_change_date | date |  | YES |  | date
|  property_ntreis | cooling | ARRAY |  | YES |  | _text
|  property_ntreis | cooling_yn | boolean |  | YES |  | bool
|  property_ntreis | copyright_notice | character varying | 500 | YES |  | varchar
|  property_ntreis | country | character varying | 2 | YES |  | varchar
|  property_ntreis | country_region | character varying | 150 | YES |  | varchar
|  property_ntreis | county_or_parish | character varying | 50 | YES |  | varchar
|  property_ntreis | covered_spaces | numeric |  | YES |  | numeric
|  property_ntreis | crops_included_yn | boolean |  | YES |  | bool
|  property_ntreis | cross_street | character varying | 50 | YES |  | varchar
|  property_ntreis | cultivated_area | numeric |  | YES |  | numeric
|  property_ntreis | cumulative_days_on_market | numeric |  | YES |  | numeric
|  property_ntreis | current_financing | ARRAY |  | YES |  | _text
|  property_ntreis | current_use | ARRAY |  | YES |  | _text
|  property_ntreis | days_in_mls | numeric |  | YES |  | numeric
|  property_ntreis | days_on_market | numeric |  | YES |  | numeric
|  property_ntreis | days_on_site | numeric |  | YES |  | numeric
|  property_ntreis | development_status | ARRAY |  | YES |  | _text
|  property_ntreis | direction_faces | character varying | 25 | YES |  | varchar
|  property_ntreis | directions | character varying | 1024 | YES |  | varchar
|  property_ntreis | disclaimer | character varying | 500 | YES |  | varchar
|  property_ntreis | disclosures | ARRAY |  | YES |  | _text
|  property_ntreis | distance_to_bus_comments | character varying | 255 | YES |  | varchar
|  property_ntreis | distance_to_bus_numeric | numeric |  | YES |  | numeric
|  property_ntreis | distance_to_bus_units | character varying | 25 | YES |  | varchar
|  property_ntreis | distance_to_electric_comments | character varying | 255 | YES |  | varchar
|  property_ntreis | distance_to_electric_numeric | numeric |  | YES |  | numeric
|  property_ntreis | distance_to_electric_units | character varying | 25 | YES |  | varchar
|  property_ntreis | distance_to_freeway_comments | character varying | 255 | YES |  | varchar
|  property_ntreis | distance_to_freeway_numeric | numeric |  | YES |  | numeric
|  property_ntreis | distance_to_freeway_units | character varying | 25 | YES |  | varchar
|  property_ntreis | distance_to_gas_comments | character varying | 255 | YES |  | varchar
|  property_ntreis | distance_to_gas_numeric | numeric |  | YES |  | numeric
|  property_ntreis | distance_to_gas_units | character varying | 25 | YES |  | varchar
|  property_ntreis | distance_to_phone_service_comments | character varying | 255 | YES |  | varchar
|  property_ntreis | distance_to_phone_service_numeric | numeric |  | YES |  | numeric
|  property_ntreis | distance_to_phone_service_units | character varying | 25 | YES |  | varchar
|  property_ntreis | distance_to_placeof_worship_comments | character varying | 255 | YES |  | varchar
|  property_ntreis | distance_to_placeof_worship_numeric | numeric |  | YES |  | numeric
|  property_ntreis | distance_to_placeof_worship_units | character varying | 25 | YES |  | varchar
|  property_ntreis | distance_to_school_bus_comments | character varying | 255 | YES |  | varchar
|  property_ntreis | distance_to_school_bus_numeric | numeric |  | YES |  | numeric
|  property_ntreis | distance_to_school_bus_units | character varying | 25 | YES |  | varchar
|  property_ntreis | distance_to_schools_comments | character varying | 255 | YES |  | varchar
|  property_ntreis | distance_to_schools_numeric | numeric |  | YES |  | numeric
|  property_ntreis | distance_to_schools_units | character varying | 25 | YES |  | varchar
|  property_ntreis | distance_to_sewer_comments | character varying | 255 | YES |  | varchar
|  property_ntreis | distance_to_sewer_numeric | numeric |  | YES |  | numeric
|  property_ntreis | distance_to_sewer_units | character varying | 25 | YES |  | varchar
|  property_ntreis | distance_to_shopping_comments | character varying | 255 | YES |  | varchar
|  property_ntreis | distance_to_shopping_numeric | numeric |  | YES |  | numeric
|  property_ntreis | distance_to_shopping_units | character varying | 25 | YES |  | varchar
|  property_ntreis | distance_to_street_comments | character varying | 255 | YES |  | varchar
|  property_ntreis | distance_to_street_numeric | numeric |  | YES |  | numeric
|  property_ntreis | distance_to_street_units | character varying | 25 | YES |  | varchar
|  property_ntreis | distance_to_water_comments | character varying | 255 | YES |  | varchar
|  property_ntreis | distance_to_water_numeric | numeric |  | YES |  | numeric
|  property_ntreis | distance_to_water_units | character varying | 25 | YES |  | varchar
|  property_ntreis | documents_available | ARRAY |  | YES |  | _text
|  property_ntreis | documents_change_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  property_ntreis | documents_count | numeric |  | YES |  | numeric
|  property_ntreis | doh1 | character varying | 25 | YES |  | varchar
|  property_ntreis | doh2 | character varying | 25 | YES |  | varchar
|  property_ntreis | doh3 | character varying | 25 | YES |  | varchar
|  property_ntreis | door_features | ARRAY |  | YES |  | _text
|  property_ntreis | dual_or_variable_rate_commission_yn | boolean |  | YES |  | bool
|  property_ntreis | electric | ARRAY |  | YES |  | _text
|  property_ntreis | electric_expense | numeric |  | YES |  | numeric
|  property_ntreis | electric_on_property_yn | boolean |  | YES |  | bool
|  property_ntreis | elementary_school | character varying | 50 | YES |  | varchar
|  property_ntreis | elementary_school_district | character varying | 50 | YES |  | varchar
|  property_ntreis | elevation | numeric |  | YES |  | numeric
|  property_ntreis | elevation_units | character varying | 10 | YES |  | varchar
|  property_ntreis | entry_level | numeric |  | YES |  | numeric
|  property_ntreis | entry_location | character varying | 50 | YES |  | varchar
|  property_ntreis | exclusions | character varying | 1024 | YES |  | varchar
|  property_ntreis | existing_lease_type | ARRAY |  | YES |  | _text
|  property_ntreis | expiration_date | date |  | YES |  | date
|  property_ntreis | exterior_features | ARRAY |  | YES |  | _text
|  property_ntreis | farm_credit_service_incl_yn | boolean |  | YES |  | bool
|  property_ntreis | farm_land_area_source | character varying | 50 | YES |  | varchar
|  property_ntreis | farm_land_area_units | character varying | 25 | YES |  | varchar
|  property_ntreis | fencing | ARRAY |  | YES |  | _text
|  property_ntreis | fha_eligibility | character varying | 25 | YES |  | varchar
|  property_ntreis | financial_data_source | ARRAY |  | YES |  | _text
|  property_ntreis | fireplace_features | ARRAY |  | YES |  | _text
|  property_ntreis | fireplaces_total | numeric |  | YES |  | numeric
|  property_ntreis | fireplace_yn | boolean |  | YES |  | bool
|  property_ntreis | flooring | ARRAY |  | YES |  | _text
|  property_ntreis | foundation_area | numeric |  | YES |  | numeric
|  property_ntreis | foundation_details | ARRAY |  | YES |  | _text
|  property_ntreis | frontage_length | character varying | 255 | YES |  | varchar
|  property_ntreis | frontage_type | ARRAY |  | YES |  | _text
|  property_ntreis | fuel_expense | numeric |  | YES |  | numeric
|  property_ntreis | furnished | character varying | 50 | YES |  | varchar
|  property_ntreis | furniture_replacement_expense | numeric |  | YES |  | numeric
|  property_ntreis | garage_spaces | numeric |  | YES |  | numeric
|  property_ntreis | garage_yn | boolean |  | YES |  | bool
|  property_ntreis | gardener_expense | numeric |  | YES |  | numeric
|  property_ntreis | grazing_permits_blm_yn | boolean |  | YES |  | bool
|  property_ntreis | grazing_permits_forest_service_yn | boolean |  | YES |  | bool
|  property_ntreis | grazing_permits_private_yn | boolean |  | YES |  | bool
|  property_ntreis | green_building_verification | jsonb |  | YES |  | jsonb
|  property_ntreis | green_building_verification_type | ARRAY |  | YES |  | _text
|  property_ntreis | green_energy_efficient | ARRAY |  | YES |  | _text
|  property_ntreis | green_energy_generation | ARRAY |  | YES |  | _text
|  property_ntreis | green_indoor_air_quality | ARRAY |  | YES |  | _text
|  property_ntreis | green_location | ARRAY |  | YES |  | _text
|  property_ntreis | green_sustainability | ARRAY |  | YES |  | _text
|  property_ntreis | green_verification_yn | boolean |  | YES |  | bool
|  property_ntreis | green_water_conservation | ARRAY |  | YES |  | _text
|  property_ntreis | gross_income | numeric |  | YES |  | numeric
|  property_ntreis | gross_living_area_ansi | numeric |  | YES |  | numeric
|  property_ntreis | gross_scheduled_income | numeric |  | YES |  | numeric
|  property_ntreis | habitable_residence_yn | boolean |  | YES |  | bool
|  property_ntreis | heating | ARRAY |  | YES |  | _text
|  property_ntreis | heating_yn | boolean |  | YES |  | bool
|  property_ntreis | high_school | character varying | 50 | YES |  | varchar
|  property_ntreis | high_school_district | character varying | 50 | YES |  | varchar
|  property_ntreis | history_transactional | jsonb |  | YES |  | jsonb
|  property_ntreis | home_warranty_yn | boolean |  | YES |  | bool
|  property_ntreis | horse_amenities | ARRAY |  | YES |  | _text
|  property_ntreis | horse_yn | boolean |  | YES |  | bool
|  property_ntreis | hours_days_of_operation | ARRAY |  | YES |  | _text
|  property_ntreis | hours_days_of_operation_description | character varying | 255 | YES |  | varchar
|  property_ntreis | inclusions | character varying | 1024 | YES |  | varchar
|  property_ntreis | income_includes | ARRAY |  | YES |  | _text
|  property_ntreis | insurance_expense | numeric |  | YES |  | numeric
|  property_ntreis | interior_features | ARRAY |  | YES |  | _text
|  property_ntreis | internet_address_display_yn | boolean |  | YES |  | bool
|  property_ntreis | internet_automated_valuation_display_yn | boolean |  | YES |  | bool
|  property_ntreis | internet_consumer_comment_yn | boolean |  | YES |  | bool
|  property_ntreis | internet_entire_listing_display_yn | boolean |  | YES |  | bool
|  property_ntreis | irrigation_source | ARRAY |  | YES |  | _text
|  property_ntreis | irrigation_water_rights_acres | numeric |  | YES |  | numeric
|  property_ntreis | irrigation_water_rights_yn | boolean |  | YES |  | bool
|  property_ntreis | labor_information | ARRAY |  | YES |  | _text
|  property_ntreis | land_lease_amount | numeric |  | YES |  | numeric
|  property_ntreis | land_lease_amount_frequency | character varying | 25 | YES |  | varchar
|  property_ntreis | land_lease_expiration_date | date |  | YES |  | date
|  property_ntreis | land_lease_yn | boolean |  | YES |  | bool
|  property_ntreis | latitude | numeric |  | YES |  | numeric
|  property_ntreis | laundry_features | ARRAY |  | YES |  | _text
|  property_ntreis | leasable_area | numeric |  | YES |  | numeric
|  property_ntreis | leasable_area_units | character varying | 25 | YES |  | varchar
|  property_ntreis | lease_amount | numeric |  | YES |  | numeric
|  property_ntreis | lease_amount_frequency | character varying | 25 | YES |  | varchar
|  property_ntreis | lease_assignable_yn | boolean |  | YES |  | bool
|  property_ntreis | lease_considered_yn | boolean |  | YES |  | bool
|  property_ntreis | lease_expiration | date |  | YES |  | date
|  property_ntreis | lease_renewal_compensation | ARRAY |  | YES |  | _text
|  property_ntreis | lease_renewal_option_yn | boolean |  | YES |  | bool
|  property_ntreis | lease_term | character varying | 25 | YES |  | varchar
|  property_ntreis | levels | ARRAY |  | YES |  | _text
|  property_ntreis | license1 | character varying | 25 | YES |  | varchar
|  property_ntreis | license2 | character varying | 25 | YES |  | varchar
|  property_ntreis | license3 | character varying | 25 | YES |  | varchar
|  property_ntreis | licenses_expense | numeric |  | YES |  | numeric
|  property_ntreis | list_agent | bigint |  | YES |  | int8
|  property_ntreis | list_agent_aor | character varying | 50 | YES |  | varchar
|  property_ntreis | list_agent_designation | ARRAY |  | YES |  | _text
|  property_ntreis | list_agent_direct_phone | character varying | 16 | YES |  | varchar
|  property_ntreis | list_agent_email | character varying | 80 | YES |  | varchar
|  property_ntreis | list_agent_fax | character varying | 16 | YES |  | varchar
|  property_ntreis | list_agent_first_name | character varying | 50 | YES |  | varchar
|  property_ntreis | list_agent_full_name | character varying | 150 | YES |  | varchar
|  property_ntreis | list_agent_home_phone | character varying | 16 | YES |  | varchar
|  property_ntreis | list_agent_key | character varying | 255 | YES |  | varchar
|  property_ntreis | list_agent_last_name | character varying | 50 | YES |  | varchar
|  property_ntreis | list_agent_middle_name | character varying | 50 | YES |  | varchar
|  property_ntreis | list_agent_mls_id | character varying | 25 | YES |  | varchar
|  property_ntreis | list_agent_mobile_phone | character varying | 16 | YES |  | varchar
|  property_ntreis | list_agent_name_prefix | character varying | 10 | YES |  | varchar
|  property_ntreis | list_agent_name_suffix | character varying | 10 | YES |  | varchar
|  property_ntreis | list_agent_national_association_id | character varying | 25 | YES |  | varchar
|  property_ntreis | list_agent_office_phone | character varying | 16 | YES |  | varchar
|  property_ntreis | list_agent_office_phone_ext | character varying | 10 | YES |  | varchar
|  property_ntreis | list_agent_pager | character varying | 16 | YES |  | varchar
|  property_ntreis | list_agent_preferred_phone | character varying | 16 | YES |  | varchar
|  property_ntreis | list_agent_preferred_phone_ext | character varying | 10 | YES |  | varchar
|  property_ntreis | list_agent_state_license | character varying | 50 | YES |  | varchar
|  property_ntreis | list_agent_toll_free_phone | character varying | 16 | YES |  | varchar
|  property_ntreis | list_agent_url | character varying | 8000 | YES |  | varchar
|  property_ntreis | list_agent_voice_mail | character varying | 16 | YES |  | varchar
|  property_ntreis | list_agent_voice_mail_ext | character varying | 10 | YES |  | varchar
|  property_ntreis | list_aor | character varying | 50 | YES |  | varchar
|  property_ntreis | listing_agreement | character varying | 50 | YES |  | varchar
|  property_ntreis | listing_contract_date | date |  | YES |  | date
|  property_ntreis | listing_id | character varying | 255 | YES |  | varchar
|  property_ntreis | listing_key | character varying | 255 | YES |  | varchar
|  property_ntreis | listing_service | character varying | 25 | YES |  | varchar
|  property_ntreis | listing_terms | ARRAY |  | YES |  | _text
|  property_ntreis | listing_url | character varying | 8000 | YES |  | varchar
|  property_ntreis | listing_url_description | character varying | 30 | YES |  | varchar
|  property_ntreis | list_office | bigint |  | YES |  | int8
|  property_ntreis | list_office_aor | character varying | 50 | YES |  | varchar
|  property_ntreis | list_office_email | character varying | 80 | YES |  | varchar
|  property_ntreis | list_office_fax | character varying | 16 | YES |  | varchar
|  property_ntreis | list_office_key | character varying | 255 | YES |  | varchar
|  property_ntreis | list_office_mls_id | character varying | 25 | YES |  | varchar
|  property_ntreis | list_office_name | character varying | 255 | YES |  | varchar
|  property_ntreis | list_office_national_association_id | character varying | 25 | YES |  | varchar
|  property_ntreis | list_office_phone | character varying | 16 | YES |  | varchar
|  property_ntreis | list_office_phone_ext | character varying | 10 | YES |  | varchar
|  property_ntreis | list_office_url | character varying | 8000 | YES |  | varchar
|  property_ntreis | list_price | numeric |  | YES |  | numeric
|  property_ntreis | list_price_low | numeric |  | YES |  | numeric
|  property_ntreis | list_team | bigint |  | YES |  | int8
|  property_ntreis | list_team_key | character varying | 255 | YES |  | varchar
|  property_ntreis | list_team_name | character varying | 50 | YES |  | varchar
|  property_ntreis | living_area | numeric |  | YES |  | numeric
|  property_ntreis | living_area_source | character varying | 50 | YES |  | varchar
|  property_ntreis | living_area_units | character varying | 25 | YES |  | varchar
|  property_ntreis | lock_box_location | character varying | 255 | YES |  | varchar
|  property_ntreis | lock_box_serial_number | character varying | 25 | YES |  | varchar
|  property_ntreis | lock_box_type | ARRAY |  | YES |  | _text
|  property_ntreis | longitude | numeric |  | YES |  | numeric
|  property_ntreis | lot_dimensions_source | character varying | 50 | YES |  | varchar
|  property_ntreis | lot_features | ARRAY |  | YES |  | _text
|  property_ntreis | lot_size_acres | numeric |  | YES |  | numeric
|  property_ntreis | lot_size_area | numeric |  | YES |  | numeric
|  property_ntreis | lot_size_dimensions | character varying | 150 | YES |  | varchar
|  property_ntreis | lot_size_source | character varying | 50 | YES |  | varchar
|  property_ntreis | lot_size_square_feet | numeric |  | YES |  | numeric
|  property_ntreis | lot_size_units | character varying | 25 | YES |  | varchar
|  property_ntreis | main_level_bathrooms | numeric |  | YES |  | numeric
|  property_ntreis | main_level_bedrooms | numeric |  | YES |  | numeric
|  property_ntreis | maintenance_expense | numeric |  | YES |  | numeric
|  property_ntreis | major_change_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  property_ntreis | major_change_type | character varying | 255 | YES |  | varchar
|  property_ntreis | make | character varying | 50 | YES |  | varchar
|  property_ntreis | manager_expense | numeric |  | YES |  | numeric
|  property_ntreis | map_coordinate | character varying | 25 | YES |  | varchar
|  property_ntreis | map_coordinate_source | character varying | 25 | YES |  | varchar
|  property_ntreis | map_url | character varying | 8000 | YES |  | varchar
|  property_ntreis | media | jsonb |  | YES |  | jsonb
|  property_ntreis | middle_or_junior_school | character varying | 50 | YES |  | varchar
|  property_ntreis | middle_or_junior_school_district | character varying | 50 | YES |  | varchar
|  property_ntreis | mls_area_major | character varying | 50 | YES |  | varchar
|  property_ntreis | mls_area_minor | character varying | 50 | YES |  | varchar
|  property_ntreis | mls_status | character varying | 50 | YES |  | varchar
|  property_ntreis | mobile_dim_units | character varying | 25 | YES |  | varchar
|  property_ntreis | mobile_home_remains_yn | boolean |  | YES |  | bool
|  property_ntreis | mobile_length | numeric |  | YES |  | numeric
|  property_ntreis | mobile_width | numeric |  | YES |  | numeric
|  property_ntreis | model | character varying | 50 | YES |  | varchar
|  property_ntreis | modification_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  property_ntreis | net_operating_income | numeric |  | YES |  | numeric
|  property_ntreis | new_construction_yn | boolean |  | YES |  | bool
|  property_ntreis | new_taxes_expense | numeric |  | YES |  | numeric
|  property_ntreis | number_of_buildings | numeric |  | YES |  | numeric
|  property_ntreis | number_of_full_time_employees | numeric |  | YES |  | numeric
|  property_ntreis | number_of_lots | numeric |  | YES |  | numeric
|  property_ntreis | number_of_pads | numeric |  | YES |  | numeric
|  property_ntreis | number_of_part_time_employees | numeric |  | YES |  | numeric
|  property_ntreis | number_of_separate_electric_meters | numeric |  | YES |  | numeric
|  property_ntreis | number_of_separate_gas_meters | numeric |  | YES |  | numeric
|  property_ntreis | number_of_separate_water_meters | numeric |  | YES |  | numeric
|  property_ntreis | number_of_units_in_community | numeric |  | YES |  | numeric
|  property_ntreis | number_of_units_leased | numeric |  | YES |  | numeric
|  property_ntreis | number_of_units_mo_mo | numeric |  | YES |  | numeric
|  property_ntreis | number_of_units_total | numeric |  | YES |  | numeric
|  property_ntreis | number_of_units_vacant | numeric |  | YES |  | numeric
|  property_ntreis | occupant_name | character varying | 50 | YES |  | varchar
|  property_ntreis | occupant_phone | character varying | 16 | YES |  | varchar
|  property_ntreis | occupant_type | character varying | 50 | YES |  | varchar
|  property_ntreis | off_market_date | date |  | YES |  | date
|  property_ntreis | off_market_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  property_ntreis | on_market_date | date |  | YES |  | date
|  property_ntreis | on_market_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  property_ntreis | open_house | jsonb |  | YES |  | jsonb
|  property_ntreis | open_house_modification_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  property_ntreis | open_parking_spaces | numeric |  | YES |  | numeric
|  property_ntreis | open_parking_yn | boolean |  | YES |  | bool
|  property_ntreis | operating_expense | numeric |  | YES |  | numeric
|  property_ntreis | operating_expense_includes | ARRAY |  | YES |  | _text
|  property_ntreis | original_entry_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  property_ntreis | original_list_price | numeric |  | YES |  | numeric
|  property_ntreis | originating_system | bigint |  | YES |  | int8
|  property_ntreis | originating_system_id | character varying | 25 | YES |  | varchar
|  property_ntreis | originating_system_key | character varying | 255 | YES |  | varchar
|  property_ntreis | originating_system_name | character varying | 255 | YES |  | varchar
|  property_ntreis | other_equipment | ARRAY |  | YES |  | _text
|  property_ntreis | other_expense | numeric |  | YES |  | numeric
|  property_ntreis | other_parking | character varying | 1024 | YES |  | varchar
|  property_ntreis | other_structures | ARRAY |  | YES |  | _text
|  property_ntreis | owner_name | character varying | 50 | YES |  | varchar
|  property_ntreis | owner_pays | ARRAY |  | YES |  | _text
|  property_ntreis | owner_phone | character varying | 16 | YES |  | varchar
|  property_ntreis | ownership | character varying | 1024 | YES |  | varchar
|  property_ntreis | ownership_type | character varying | 50 | YES |  | varchar
|  property_ntreis | parcel_number | character varying | 50 | YES |  | varchar
|  property_ntreis | parking_features | ARRAY |  | YES |  | _text
|  property_ntreis | parking_total | numeric |  | YES |  | numeric
|  property_ntreis | park_manager_name | character varying | 50 | YES |  | varchar
|  property_ntreis | park_manager_phone | character varying | 16 | YES |  | varchar
|  property_ntreis | park_name | character varying | 50 | YES |  | varchar
|  property_ntreis | pasture_area | numeric |  | YES |  | numeric
|  property_ntreis | patio_and_porch_features | ARRAY |  | YES |  | _text
|  property_ntreis | pending_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  property_ntreis | pest_control_expense | numeric |  | YES |  | numeric
|  property_ntreis | pets_allowed | ARRAY |  | YES |  | _text
|  property_ntreis | photos_change_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  property_ntreis | photos_count | numeric |  | YES |  | numeric
|  property_ntreis | pool_expense | numeric |  | YES |  | numeric
|  property_ntreis | pool_features | ARRAY |  | YES |  | _text
|  property_ntreis | pool_private_yn | boolean |  | YES |  | bool
|  property_ntreis | possession | ARRAY |  | YES |  | _text
|  property_ntreis | possible_use | ARRAY |  | YES |  | _text
|  property_ntreis | postal_city | character varying | 50 | YES |  | varchar
|  property_ntreis | postal_code | character varying | 10 | YES |  | varchar
|  property_ntreis | postal_code_plus4 | character varying | 4 | YES |  | varchar
|  property_ntreis | power_production | jsonb |  | YES |  | jsonb
|  property_ntreis | power_production_type | ARRAY |  | YES |  | _text
|  property_ntreis | power_production_yn | boolean |  | YES |  | bool
|  property_ntreis | previous_list_price | numeric |  | YES |  | numeric
|  property_ntreis | price_change_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  property_ntreis | private_office_remarks | character varying | 4000 | YES |  | varchar
|  property_ntreis | private_remarks | character varying | 4000 | YES |  | varchar
|  property_ntreis | professional_management_expense | numeric |  | YES |  | numeric
|  property_ntreis | property_attached_yn | boolean |  | YES |  | bool
|  property_ntreis | property_condition | ARRAY |  | YES |  | _text
|  property_ntreis | property_sub_type | character varying | 50 | YES |  | varchar
|  property_ntreis | property_time_zone_name | character varying | 150 | YES |  | varchar
|  property_ntreis | property_time_zone_observes_dst_yn | boolean |  | YES |  | bool
|  property_ntreis | property_time_zone_standard_offset | numeric |  | YES |  | numeric
|  property_ntreis | property_type | character varying | 50 | YES |  | varchar
|  property_ntreis | public_remarks | character varying | 4000 | YES |  | varchar
|  property_ntreis | public_survey_range | character varying | 20 | YES |  | varchar
|  property_ntreis | public_survey_section | character varying | 20 | YES |  | varchar
|  property_ntreis | public_survey_township | character varying | 20 | YES |  | varchar
|  property_ntreis | purchase_contract_date | date |  | YES |  | date
|  property_ntreis | range_area | numeric |  | YES |  | numeric
|  property_ntreis | rent_control_yn | boolean |  | YES |  | bool
|  property_ntreis | rent_includes | ARRAY |  | YES |  | _text
|  property_ntreis | road_frontage_type | ARRAY |  | YES |  | _text
|  property_ntreis | road_responsibility | ARRAY |  | YES |  | _text
|  property_ntreis | road_surface_type | ARRAY |  | YES |  | _text
|  property_ntreis | roof | ARRAY |  | YES |  | _text
|  property_ntreis | rooms | jsonb |  | YES |  | jsonb
|  property_ntreis | rooms_total | numeric |  | YES |  | numeric
|  property_ntreis | room_type | ARRAY |  | YES |  | _text
|  property_ntreis | rv_parking_dimensions | character varying | 50 | YES |  | varchar
|  property_ntreis | seating_capacity | numeric |  | YES |  | numeric
|  property_ntreis | security_features | ARRAY |  | YES |  | _text
|  property_ntreis | senior_community_yn | boolean |  | YES |  | bool
|  property_ntreis | serial_u | character varying | 25 | YES |  | varchar
|  property_ntreis | serial_x | character varying | 25 | YES |  | varchar
|  property_ntreis | serial_xx | character varying | 25 | YES |  | varchar
|  property_ntreis | sewer | ARRAY |  | YES |  | _text
|  property_ntreis | showing_advance_notice | numeric |  | YES |  | numeric
|  property_ntreis | showing_attended_yn | boolean |  | YES |  | bool
|  property_ntreis | showing_considerations | ARRAY |  | YES |  | _text
|  property_ntreis | showing_contact_name | character varying | 40 | YES |  | varchar
|  property_ntreis | showing_contact_phone | character varying | 16 | YES |  | varchar
|  property_ntreis | showing_contact_phone_ext | character varying | 10 | YES |  | varchar
|  property_ntreis | showing_contact_type | ARRAY |  | YES |  | _text
|  property_ntreis | showing_days | ARRAY |  | YES |  | _text
|  property_ntreis | showing_end_time | timestamp with time zone |  | YES |  | timestamptz
|  property_ntreis | showing_instructions | character varying | 4000 | YES |  | varchar
|  property_ntreis | showing_requirements | ARRAY |  | YES |  | _text
|  property_ntreis | showing_service_name | character varying | 50 | YES |  | varchar
|  property_ntreis | showing_start_time | timestamp with time zone |  | YES |  | timestamptz
|  property_ntreis | sign_on_property_yn | boolean |  | YES |  | bool
|  property_ntreis | simple_days_on_market | numeric |  | YES |  | numeric
|  property_ntreis | skirt | ARRAY |  | YES |  | _text
|  property_ntreis | social_media | jsonb |  | YES |  | jsonb
|  property_ntreis | source_system | bigint |  | YES |  | int8
|  property_ntreis | source_system_id | character varying | 25 | YES |  | varchar
|  property_ntreis | source_system_key | character varying | 255 | YES |  | varchar
|  property_ntreis | source_system_name | character varying | 255 | YES |  | varchar
|  property_ntreis | spa_features | ARRAY |  | YES |  | _text
|  property_ntreis | spa_yn | boolean |  | YES |  | bool
|  property_ntreis | special_licenses | ARRAY |  | YES |  | _text
|  property_ntreis | special_listing_conditions | ARRAY |  | YES |  | _text
|  property_ntreis | standard_status | character varying | 25 | YES |  | varchar
|  property_ntreis | start_showing_date | date |  | YES |  | date
|  property_ntreis | state_or_province | character varying | 2 | YES |  | varchar
|  property_ntreis | state_region | character varying | 150 | YES |  | varchar
|  property_ntreis | status_change_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  property_ntreis | stories | numeric |  | YES |  | numeric
|  property_ntreis | stories_total | numeric |  | YES |  | numeric
|  property_ntreis | street_additional_info | character varying | 50 | YES |  | varchar
|  property_ntreis | street_dir_prefix | character varying | 15 | YES |  | varchar
|  property_ntreis | street_dir_suffix | character varying | 15 | YES |  | varchar
|  property_ntreis | street_name | character varying | 50 | YES |  | varchar
|  property_ntreis | street_number | character varying | 25 | YES |  | varchar
|  property_ntreis | street_number_numeric | numeric |  | YES |  | numeric
|  property_ntreis | street_suffix | character varying | 25 | YES |  | varchar
|  property_ntreis | street_suffix_modifier | character varying | 25 | YES |  | varchar
|  property_ntreis | structure_type | ARRAY |  | YES |  | _text
|  property_ntreis | sub_agency_compensation | character varying | 25 | YES |  | varchar
|  property_ntreis | sub_agency_compensation_type | character varying | 25 | YES |  | varchar
|  property_ntreis | subdivision_name | character varying | 50 | YES |  | varchar
|  property_ntreis | supplies_expense | numeric |  | YES |  | numeric
|  property_ntreis | syndicate_to | ARRAY |  | YES |  | _text
|  property_ntreis | syndication_remarks | character varying | 4000 | YES |  | varchar
|  property_ntreis | tax_annual_amount | numeric |  | YES |  | numeric
|  property_ntreis | tax_annual_amount_per_living_area_unit | numeric |  | YES |  | numeric
|  property_ntreis | tax_annual_amount_per_square_foot | numeric |  | YES |  | numeric
|  property_ntreis | tax_assessed_value | numeric |  | YES |  | numeric
|  property_ntreis | tax_block | character varying | 25 | YES |  | varchar
|  property_ntreis | tax_book_number | character varying | 25 | YES |  | varchar
|  property_ntreis | tax_legal_description | character varying | 6000 | YES |  | varchar
|  property_ntreis | tax_lot | character varying | 25 | YES |  | varchar
|  property_ntreis | tax_map_number | character varying | 25 | YES |  | varchar
|  property_ntreis | tax_other_annual_assessment_amount | numeric |  | YES |  | numeric
|  property_ntreis | tax_parcel_letter | character varying | 25 | YES |  | varchar
|  property_ntreis | tax_status_current | ARRAY |  | YES |  | _text
|  property_ntreis | tax_tract | character varying | 25 | YES |  | varchar
|  property_ntreis | tax_year | numeric |  | YES |  | numeric
|  property_ntreis | tenant_pays | ARRAY |  | YES |  | _text
|  property_ntreis | topography | character varying | 255 | YES |  | varchar
|  property_ntreis | total_actual_rent | numeric |  | YES |  | numeric
|  property_ntreis | township | character varying | 50 | YES |  | varchar
|  property_ntreis | transaction_broker_compensation | character varying | 25 | YES |  | varchar
|  property_ntreis | transaction_broker_compensation_type | character varying | 25 | YES |  | varchar
|  property_ntreis | trash_expense | numeric |  | YES |  | numeric
|  property_ntreis | unit_number | character varying | 25 | YES |  | varchar
|  property_ntreis | units_furnished | character varying | 25 | YES |  | varchar
|  property_ntreis | unit_types | jsonb |  | YES |  | jsonb
|  property_ntreis | unit_type_type | ARRAY |  | YES |  | _text
|  property_ntreis | universal_property_id | character varying | 128 | YES |  | varchar
|  property_ntreis | universal_property_sub_id | character varying | 128 | YES |  | varchar
|  property_ntreis | unparsed_address | character varying | 255 | YES |  | varchar
|  property_ntreis | utilities | ARRAY |  | YES |  | _text
|  property_ntreis | vacancy_allowance | numeric |  | YES |  | numeric
|  property_ntreis | vacancy_allowance_rate | numeric |  | YES |  | numeric
|  property_ntreis | vegetation | ARRAY |  | YES |  | _text
|  property_ntreis | videos_change_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  property_ntreis | videos_count | numeric |  | YES |  | numeric
|  property_ntreis | view | ARRAY |  | YES |  | _text
|  property_ntreis | view_yn | boolean |  | YES |  | bool
|  property_ntreis | virtual_tour_url_branded | character varying | 8000 | YES |  | varchar
|  property_ntreis | virtual_tour_url_unbranded | character varying | 8000 | YES |  | varchar
|  property_ntreis | walk_score | numeric |  | YES |  | numeric
|  property_ntreis | water_body_name | character varying | 50 | YES |  | varchar
|  property_ntreis | waterfront_features | ARRAY |  | YES |  | _text
|  property_ntreis | waterfront_yn | boolean |  | YES |  | bool
|  property_ntreis | water_sewer_expense | numeric |  | YES |  | numeric
|  property_ntreis | water_source | ARRAY |  | YES |  | _text
|  property_ntreis | window_features | ARRAY |  | YES |  | _text
|  property_ntreis | withdrawn_date | date |  | YES |  | date
|  property_ntreis | wooded_area | numeric |  | YES |  | numeric
|  property_ntreis | workmans_compensation_expense | numeric |  | YES |  | numeric
|  property_ntreis | year_built | numeric |  | YES |  | numeric
|  property_ntreis | year_built_details | character varying | 1024 | YES |  | varchar
|  property_ntreis | year_built_effective | numeric |  | YES |  | numeric
|  property_ntreis | year_built_source | character varying | 60 | YES |  | varchar
|  property_ntreis | year_established | numeric |  | YES |  | numeric
|  property_ntreis | years_current_owner | numeric |  | YES |  | numeric
|  property_ntreis | zoning | character varying | 25 | YES |  | varchar
|  property_ntreis | zoning_description | character varying | 255 | YES |  | varchar
|  property_ntreis | description_embedding | USER-DEFINED |  | YES |  | vector
|  property_ntreis | created_at | timestamp with time zone |  | YES | now() | timestamptz
|  property_ntreis | updated_at | timestamp with time zone |  | YES | now() | timestamptz
|  property_power_production | id | bigint |  | NO | nextval('property_power_production_id_seq'::regclass) | int8
|  property_power_production | mls_id | integer |  | NO |  | int4
|  property_power_production | history_transactional | jsonb |  | YES |  | jsonb
|  property_power_production | listing | bigint |  | YES |  | int8
|  property_power_production | listing_id | character varying | 255 | YES |  | varchar
|  property_power_production | listing_key | character varying | 255 | YES |  | varchar
|  property_power_production | modification_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  property_power_production | power_production_annual | numeric |  | YES |  | numeric
|  property_power_production | power_production_annual_status | character varying | 25 | YES |  | varchar
|  property_power_production | power_production_key | character varying | 255 | YES |  | varchar
|  property_power_production | power_production_ownership | character varying | 25 | YES |  | varchar
|  property_power_production | power_production_size | numeric |  | YES |  | numeric
|  property_power_production | power_production_type | character varying | 1024 | YES |  | varchar
|  property_power_production | power_production_year_install | numeric |  | YES |  | numeric
|  property_power_production | created_at | timestamp with time zone |  | YES | now() | timestamptz
|  property_power_production | updated_at | timestamp with time zone |  | YES | now() | timestamptz
|  property_power_storage | id | bigint |  | NO | nextval('property_power_storage_id_seq'::regclass) | int8
|  property_power_storage | mls_id | integer |  | NO |  | int4
|  property_power_storage | date_of_installation | date |  | YES |  | date
|  property_power_storage | information_source | character varying | 255 | YES |  | varchar
|  property_power_storage | modification_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  property_power_storage | nameplate_capacity | numeric |  | YES |  | numeric
|  property_power_storage | power_storage_key | character varying | 255 | YES |  | varchar
|  property_power_storage | power_storage_type | character varying | 50 | YES |  | varchar
|  property_power_storage | created_at | timestamp with time zone |  | YES | now() | timestamptz
|  property_power_storage | updated_at | timestamp with time zone |  | YES | now() | timestamptz
|  property_rooms | id | bigint |  | NO | nextval('property_rooms_id_seq'::regclass) | int8
|  property_rooms | mls_id | integer |  | NO |  | int4
|  property_rooms | bedroom_closet_type | character varying | 25 | YES |  | varchar
|  property_rooms | history_transactional | jsonb |  | YES |  | jsonb
|  property_rooms | listing | bigint |  | YES |  | int8
|  property_rooms | listing_id | character varying | 255 | YES |  | varchar
|  property_rooms | listing_key | character varying | 255 | YES |  | varchar
|  property_rooms | modification_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  property_rooms | room_area | numeric |  | YES |  | numeric
|  property_rooms | room_area_source | character varying | 50 | YES |  | varchar
|  property_rooms | room_area_units | character varying | 25 | YES |  | varchar
|  property_rooms | room_description | character varying | 1024 | YES |  | varchar
|  property_rooms | room_dimensions | character varying | 50 | YES |  | varchar
|  property_rooms | room_features | ARRAY |  | YES |  | _text
|  property_rooms | room_key | character varying | 255 | YES |  | varchar
|  property_rooms | room_length | numeric |  | YES |  | numeric
|  property_rooms | room_length_width_source | character varying | 50 | YES |  | varchar
|  property_rooms | room_length_width_units | character varying | 25 | YES |  | varchar
|  property_rooms | room_level | character varying | 25 | YES |  | varchar
|  property_rooms | room_type | character varying | 1024 | YES |  | varchar
|  property_rooms | room_width | numeric |  | YES |  | numeric
|  property_rooms | created_at | timestamp with time zone |  | YES | now() | timestamptz
|  property_rooms | updated_at | timestamp with time zone |  | YES | now() | timestamptz
|  property_unit_types | id | bigint |  | NO | nextval('property_unit_types_id_seq'::regclass) | int8
|  property_unit_types | mls_id | integer |  | NO |  | int4
|  property_unit_types | history_transactional | jsonb |  | YES |  | jsonb
|  property_unit_types | listing | bigint |  | YES |  | int8
|  property_unit_types | listing_id | character varying | 255 | YES |  | varchar
|  property_unit_types | listing_key | character varying | 255 | YES |  | varchar
|  property_unit_types | modification_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  property_unit_types | unit_type_actual_rent | numeric |  | YES |  | numeric
|  property_unit_types | unit_type_baths_total | numeric |  | YES |  | numeric
|  property_unit_types | unit_type_beds_total | numeric |  | YES |  | numeric
|  property_unit_types | unit_type_description | character varying | 1024 | YES |  | varchar
|  property_unit_types | unit_type_furnished | character varying | 20 | YES |  | varchar
|  property_unit_types | unit_type_garage_attached_yn | boolean |  | YES |  | bool
|  property_unit_types | unit_type_garage_spaces | numeric |  | YES |  | numeric
|  property_unit_types | unit_type_key | character varying | 255 | YES |  | varchar
|  property_unit_types | unit_type_pro_forma | numeric |  | YES |  | numeric
|  property_unit_types | unit_type_total_rent | numeric |  | YES |  | numeric
|  property_unit_types | unit_type_type | character varying | 1024 | YES |  | varchar
|  property_unit_types | unit_type_units_total | numeric |  | YES |  | numeric
|  property_unit_types | created_at | timestamp with time zone |  | YES | now() | timestamptz
|  property_unit_types | updated_at | timestamp with time zone |  | YES | now() | timestamptz
|  prospecting | id | bigint |  | NO | nextval('prospecting_id_seq'::regclass) | int8
|  prospecting | mls_id | integer |  | NO |  | int4
|  prospecting | active_yn | boolean |  | YES |  | bool
|  prospecting | bcc_email_list | character varying | 1024 | YES |  | varchar
|  prospecting | bcc_me_yn | boolean |  | YES |  | bool
|  prospecting | cc_email_list | character varying | 1024 | YES |  | varchar
|  prospecting | client_activated_yn | boolean |  | YES |  | bool
|  prospecting | concierge_notifications_yn | boolean |  | YES |  | bool
|  prospecting | concierge_yn | boolean |  | YES |  | bool
|  prospecting | contact_key | character varying | 255 | YES |  | varchar
|  prospecting | daily_schedule | ARRAY |  | YES |  | _text
|  prospecting | display_template_id | character varying | 25 | YES |  | varchar
|  prospecting | language | character varying | 25 | YES |  | varchar
|  prospecting | last_new_changed_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  prospecting | last_viewed_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  prospecting | message_new | character varying | 4000 | YES |  | varchar
|  prospecting | message_revise | character varying | 4000 | YES |  | varchar
|  prospecting | message_update | character varying | 4000 | YES |  | varchar
|  prospecting | modification_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  prospecting | next_send_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  prospecting | owner_member_id | character varying | 25 | YES |  | varchar
|  prospecting | owner_member_key | character varying | 255 | YES |  | varchar
|  prospecting | prospecting_key | character varying | 255 | YES |  | varchar
|  prospecting | reason_active_or_disabled | character varying | 50 | YES |  | varchar
|  prospecting | saved_search_key | character varying | 255 | YES |  | varchar
|  prospecting | schedule_type | character varying | 25 | YES |  | varchar
|  prospecting | subject | character varying | 255 | YES |  | varchar
|  prospecting | to_email_list | character varying | 1024 | YES |  | varchar
|  prospecting | created_at | timestamp with time zone |  | YES | now() | timestamptz
|  prospecting | updated_at | timestamp with time zone |  | YES | now() | timestamptz
|  queue | id | bigint |  | NO | nextval('queue_id_seq'::regclass) | int8
|  queue | mls_id | integer |  | NO |  | int4
|  queue | class_name | character varying | 50 | YES |  | varchar
|  queue | modification_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  queue | originating_system_id | character varying | 25 | YES |  | varchar
|  queue | originating_system_name | character varying | 255 | YES |  | varchar
|  queue | originating_system_queue_key | character varying | 255 | YES |  | varchar
|  queue | queue_transaction_key | character varying | 255 | YES |  | varchar
|  queue | queue_transaction_type | character varying | 255 | YES |  | varchar
|  queue | resource_name | character varying | 50 | YES |  | varchar
|  queue | resource_record_id | character varying | 255 | YES |  | varchar
|  queue | resource_record_key | character varying | 255 | YES |  | varchar
|  queue | source_system_id | character varying | 25 | YES |  | varchar
|  queue | source_system_name | character varying | 255 | YES |  | varchar
|  queue | source_system_queue_key | character varying | 255 | YES |  | varchar
|  queue | created_at | timestamp with time zone |  | YES | now() | timestamptz
|  queue | updated_at | timestamp with time zone |  | YES | now() | timestamptz
|  reso_lookups | id | integer |  | NO | nextval('reso_lookups_id_seq'::regclass) | int4
|  reso_lookups | lookup_name | character varying | 255 | NO |  | varchar
|  reso_lookups | standard_value | character varying | 255 | NO |  | varchar
|  reso_lookups | legacy_value | character varying | 255 | YES |  | varchar
|  reso_lookups | definition | text |  | YES |  | text
|  reso_lookups | element_status | character varying | 50 | YES |  | varchar
|  rules | id | bigint |  | NO | nextval('rules_id_seq'::regclass) | int8
|  rules | mls_id | integer |  | NO |  | int4
|  rules | class_name | character varying | 50 | YES |  | varchar
|  rules | field_key | character varying | 255 | YES |  | varchar
|  rules | field_name | character varying | 255 | YES |  | varchar
|  rules | history_transactional | jsonb |  | YES |  | jsonb
|  rules | modification_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  rules | original_entry_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  rules | originating_system | bigint |  | YES |  | int8
|  rules | originating_system_id | character varying | 25 | YES |  | varchar
|  rules | originating_system_name | character varying | 255 | YES |  | varchar
|  rules | originating_system_rule_key | character varying | 255 | YES |  | varchar
|  rules | resource_name | character varying | 50 | YES |  | varchar
|  rules | rule_action | character varying | 8000 | YES |  | varchar
|  rules | rule_description | character varying | 8000 | YES |  | varchar
|  rules | rule_enabled_yn | boolean |  | YES |  | bool
|  rules | rule_error_text | character varying | 8000 | YES |  | varchar
|  rules | rule_expression | character varying | 8000 | YES |  | varchar
|  rules | rule_format | character varying | 50 | YES |  | varchar
|  rules | rule_help_text | character varying | 8000 | YES |  | varchar
|  rules | rule_key | character varying | 255 | YES |  | varchar
|  rules | rule_name | character varying | 255 | YES |  | varchar
|  rules | rule_order | numeric |  | YES |  | numeric
|  rules | rule_type | character varying | 50 | YES |  | varchar
|  rules | rule_version | character varying | 255 | YES |  | varchar
|  rules | rule_warning_text | character varying | 8000 | YES |  | varchar
|  rules | source_system | bigint |  | YES |  | int8
|  rules | source_system_history_key | character varying | 255 | YES |  | varchar
|  rules | source_system_id | character varying | 25 | YES |  | varchar
|  rules | source_system_name | character varying | 255 | YES |  | varchar
|  rules | created_at | timestamp with time zone |  | YES | now() | timestamptz
|  rules | updated_at | timestamp with time zone |  | YES | now() | timestamptz
|  saved_search | id | bigint |  | NO | nextval('saved_search_id_seq'::regclass) | int8
|  saved_search | mls_id | integer |  | NO |  | int4
|  saved_search | class_name | character varying | 50 | YES |  | varchar
|  saved_search | history_transactional | jsonb |  | YES |  | jsonb
|  saved_search | member | bigint |  | YES |  | int8
|  saved_search | member_key | character varying | 255 | YES |  | varchar
|  saved_search | member_mls_id | character varying | 25 | YES |  | varchar
|  saved_search | modification_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  saved_search | original_entry_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  saved_search | originating_system | bigint |  | YES |  | int8
|  saved_search | originating_system_id | character varying | 25 | YES |  | varchar
|  saved_search | originating_system_key | character varying | 255 | YES |  | varchar
|  saved_search | originating_system_member_key | character varying | 255 | YES |  | varchar
|  saved_search | originating_system_member_name | character varying | 255 | YES |  | varchar
|  saved_search | originating_system_name | character varying | 255 | YES |  | varchar
|  saved_search | resource_name | character varying | 50 | YES |  | varchar
|  saved_search | saved_search_description | character varying | 4000 | YES |  | varchar
|  saved_search | saved_search_key | character varying | 255 | YES |  | varchar
|  saved_search | saved_search_name | character varying | 255 | YES |  | varchar
|  saved_search | saved_search_type | character varying | 50 | YES |  | varchar
|  saved_search | search_query | character varying | 8000 | YES |  | varchar
|  saved_search | search_query_exception_details | character varying | 255 | YES |  | varchar
|  saved_search | search_query_exceptions | character varying | 50 | YES |  | varchar
|  saved_search | search_query_human_readable | character varying | 255 | YES |  | varchar
|  saved_search | search_query_type | character varying | 50 | YES |  | varchar
|  saved_search | source_system | bigint |  | YES |  | int8
|  saved_search | source_system_id | character varying | 25 | YES |  | varchar
|  saved_search | source_system_key | character varying | 255 | YES |  | varchar
|  saved_search | source_system_name | character varying | 255 | YES |  | varchar
|  saved_search | created_at | timestamp with time zone |  | YES | now() | timestamptz
|  saved_search | updated_at | timestamp with time zone |  | YES | now() | timestamptz
|  showing | id | bigint |  | NO | nextval('showing_id_seq'::regclass) | int8
|  showing | mls_id | integer |  | NO |  | int4
|  showing | agent_originating_system_id | character varying | 25 | YES |  | varchar
|  showing | agent_originating_system_name | character varying | 255 | YES |  | varchar
|  showing | agent_source_system_id | character varying | 25 | YES |  | varchar
|  showing | agent_source_system_name | character varying | 255 | YES |  | varchar
|  showing | listing_id | character varying | 255 | YES |  | varchar
|  showing | listing_key | character varying | 255 | YES |  | varchar
|  showing | listing_originating_system_id | character varying | 25 | YES |  | varchar
|  showing | listing_originating_system_name | character varying | 255 | YES |  | varchar
|  showing | listing_source_system_id | character varying | 25 | YES |  | varchar
|  showing | listing_source_system_name | character varying | 255 | YES |  | varchar
|  showing | modification_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  showing | original_entry_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  showing | originating_system_agent_key | character varying | 255 | YES |  | varchar
|  showing | originating_system_listing_key | character varying | 255 | YES |  | varchar
|  showing | originating_system_showing_key | character varying | 255 | YES |  | varchar
|  showing | showing_agent_key | character varying | 255 | YES |  | varchar
|  showing | showing_agent_mls_id | character varying | 25 | YES |  | varchar
|  showing | showing_allowed | boolean |  | YES |  | bool
|  showing | showing_end_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  showing | showing_id | character varying | 255 | YES |  | varchar
|  showing | showing_key | character varying | 255 | YES |  | varchar
|  showing | showing_originating_system_id | character varying | 25 | YES |  | varchar
|  showing | showing_originating_system_name | character varying | 255 | YES |  | varchar
|  showing | showing_requested_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  showing | showing_source_system_id | character varying | 25 | YES |  | varchar
|  showing | showing_source_system_name | character varying | 255 | YES |  | varchar
|  showing | showing_start_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  showing | showing_status | character varying | 50 | YES |  | varchar
|  showing | showing_time_zone | character varying | 150 | YES |  | varchar
|  showing | showing_url | character varying | 255 | YES |  | varchar
|  showing | source_system_agent_key | character varying | 255 | YES |  | varchar
|  showing | source_system_listing_key | character varying | 255 | YES |  | varchar
|  showing | source_system_showing_key | character varying | 255 | YES |  | varchar
|  showing | created_at | timestamp with time zone |  | YES | now() | timestamptz
|  showing | updated_at | timestamp with time zone |  | YES | now() | timestamptz
|  showing_appointment | id | bigint |  | NO | nextval('showing_appointment_id_seq'::regclass) | int8
|  showing_appointment | mls_id | integer |  | NO |  | int4
|  showing_appointment | modification_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  showing_appointment | showing_agent_key | character varying | 27 | YES |  | varchar
|  showing_appointment | showing_agent_mls_id | character varying | 255 | YES |  | varchar
|  showing_appointment | showing_appointment_date | date |  | YES |  | date
|  showing_appointment | showing_appointment_end_time | timestamp with time zone |  | YES |  | timestamptz
|  showing_appointment | showing_appointment_id | character varying | 255 | YES |  | varchar
|  showing_appointment | showing_appointment_key | character varying | 255 | YES |  | varchar
|  showing_appointment | showing_appointment_method | ARRAY |  | YES |  | _text
|  showing_appointment | showing_appointment_start_time | timestamp with time zone |  | YES |  | timestamptz
|  showing_appointment | showing_appointment_status | character varying | 27 | YES |  | varchar
|  showing_appointment | showing_id | character varying | 25 | YES |  | varchar
|  showing_appointment | showing_key | character varying | 255 | YES |  | varchar
|  showing_appointment | created_at | timestamp with time zone |  | YES | now() | timestamptz
|  showing_appointment | updated_at | timestamp with time zone |  | YES | now() | timestamptz
|  showing_availability | id | bigint |  | NO | nextval('showing_availability_id_seq'::regclass) | int8
|  showing_availability | mls_id | integer |  | NO |  | int4
|  showing_availability | modification_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  showing_availability | showing_availability_key | character varying | 255 | YES |  | varchar
|  showing_availability | showing_available_end_time | timestamp with time zone |  | YES |  | timestamptz
|  showing_availability | showing_available_start_time | timestamp with time zone |  | YES |  | timestamptz
|  showing_availability | showing_date | date |  | YES |  | date
|  showing_availability | showing_id | character varying | 255 | YES |  | varchar
|  showing_availability | showing_key | character varying | 255 | YES |  | varchar
|  showing_availability | showing_maximum_duration | character varying | 50 | YES |  | varchar
|  showing_availability | showing_method | ARRAY |  | YES |  | _text
|  showing_availability | showing_minimum_duration | character varying | 50 | YES |  | varchar
|  showing_availability | unique_organization_identifier | character varying | 25 | YES |  | varchar
|  showing_availability | universal_property_id | character varying | 128 | YES |  | varchar
|  showing_availability | created_at | timestamp with time zone |  | YES | now() | timestamptz
|  showing_availability | updated_at | timestamp with time zone |  | YES | now() | timestamptz
|  showing_request | id | bigint |  | NO | nextval('showing_request_id_seq'::regclass) | int8
|  showing_request | mls_id | integer |  | NO |  | int4
|  showing_request | modification_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  showing_request | showing_agent_key | character varying | 255 | YES |  | varchar
|  showing_request | showing_agent_mls_id | character varying | 25 | YES |  | varchar
|  showing_request | showing_id | character varying | 255 | YES |  | varchar
|  showing_request | showing_key | character varying | 255 | YES |  | varchar
|  showing_request | showing_method_request | ARRAY |  | YES |  | _text
|  showing_request | showing_request_date | date |  | YES |  | date
|  showing_request | showing_request_duration | character varying | 50 | YES |  | varchar
|  showing_request | showing_requested_date | date |  | YES |  | date
|  showing_request | showing_requested_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  showing_request | showing_request_end_time | timestamp with time zone |  | YES |  | timestamptz
|  showing_request | showing_request_id | character varying | 255 | YES |  | varchar
|  showing_request | showing_request_key | character varying | 255 | YES |  | varchar
|  showing_request | showing_request_notes | character varying | 255 | YES |  | varchar
|  showing_request | showing_requestor | ARRAY |  | YES |  | _text
|  showing_request | showing_request_start_time | timestamp with time zone |  | YES |  | timestamptz
|  showing_request | showing_request_type | ARRAY |  | YES |  | _text
|  showing_request | created_at | timestamp with time zone |  | YES | now() | timestamptz
|  showing_request | updated_at | timestamp with time zone |  | YES | now() | timestamptz
|  social_media | id | bigint |  | NO | nextval('social_media_id_seq'::regclass) | int8
|  social_media | mls_id | integer |  | NO |  | int4
|  social_media | class_name | character varying | 255 | YES |  | varchar
|  social_media | display_name | text |  | YES |  | text
|  social_media | history_transactional | jsonb |  | YES |  | jsonb
|  social_media | modification_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  social_media | resource_name | character varying | 50 | YES |  | varchar
|  social_media | resource_record_id | character varying | 255 | YES |  | varchar
|  social_media | resource_record_key | character varying | 255 | YES |  | varchar
|  social_media | social_media_key | character varying | 255 | YES |  | varchar
|  social_media | social_media_type | character varying | 50 | YES |  | varchar
|  social_media | social_media_url_or_id | character varying | 8000 | YES |  | varchar
|  social_media | created_at | timestamp with time zone |  | YES | now() | timestamptz
|  social_media | updated_at | timestamp with time zone |  | YES | now() | timestamptz
|  team_members | id | bigint |  | NO | nextval('team_members_id_seq'::regclass) | int8
|  team_members | mls_id | integer |  | NO |  | int4
|  team_members | history_transactional | jsonb |  | YES |  | jsonb
|  team_members | member | bigint |  | YES |  | int8
|  team_members | member_key | character varying | 255 | YES |  | varchar
|  team_members | member_login_id | character varying | 25 | YES |  | varchar
|  team_members | member_mls_id | character varying | 25 | YES |  | varchar
|  team_members | modification_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  team_members | original_entry_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  team_members | originating_system | bigint |  | YES |  | int8
|  team_members | originating_system_id | character varying | 25 | YES |  | varchar
|  team_members | originating_system_key | character varying | 255 | YES |  | varchar
|  team_members | originating_system_name | character varying | 255 | YES |  | varchar
|  team_members | source_system | bigint |  | YES |  | int8
|  team_members | source_system_id | character varying | 25 | YES |  | varchar
|  team_members | source_system_key | character varying | 255 | YES |  | varchar
|  team_members | source_system_name | character varying | 255 | YES |  | varchar
|  team_members | team_impersonation_level | character varying | 50 | YES |  | varchar
|  team_members | team_key | character varying | 255 | YES |  | varchar
|  team_members | team_member_key | character varying | 255 | YES |  | varchar
|  team_members | team_member_national_association_id | character varying | 25 | YES |  | varchar
|  team_members | team_member_state_license | character varying | 50 | YES |  | varchar
|  team_members | team_member_type | character varying | 50 | YES |  | varchar
|  team_members | created_at | timestamp with time zone |  | YES | now() | timestamptz
|  team_members | updated_at | timestamp with time zone |  | YES | now() | timestamptz
|  teams | id | bigint |  | NO | nextval('teams_id_seq'::regclass) | int8
|  teams | mls_id | integer |  | NO |  | int4
|  teams | history_transactional | jsonb |  | YES |  | jsonb
|  teams | media | jsonb |  | YES |  | jsonb
|  teams | modification_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  teams | original_entry_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  teams | originating_system | bigint |  | YES |  | int8
|  teams | originating_system_id | character varying | 25 | YES |  | varchar
|  teams | originating_system_key | character varying | 255 | YES |  | varchar
|  teams | originating_system_name | character varying | 255 | YES |  | varchar
|  teams | social_media_type | character varying | 25 | YES |  | varchar
|  teams | source_system | bigint |  | YES |  | int8
|  teams | source_system_id | character varying | 25 | YES |  | varchar
|  teams | source_system_key | character varying | 255 | YES |  | varchar
|  teams | source_system_name | character varying | 255 | YES |  | varchar
|  teams | team_address1 | character varying | 50 | YES |  | varchar
|  teams | team_address2 | character varying | 50 | YES |  | varchar
|  teams | team_carrier_route | character varying | 9 | YES |  | varchar
|  teams | team_city | character varying | 50 | YES |  | varchar
|  teams | team_country | character varying | 2 | YES |  | varchar
|  teams | team_county_or_parish | character varying | 50 | YES |  | varchar
|  teams | team_description | character varying | 1024 | YES |  | varchar
|  teams | team_direct_phone | character varying | 16 | YES |  | varchar
|  teams | team_email | character varying | 80 | YES |  | varchar
|  teams | team_fax | character varying | 16 | YES |  | varchar
|  teams | team_key | character varying | 255 | YES |  | varchar
|  teams | team_lead | bigint |  | YES |  | int8
|  teams | team_lead_key | character varying | 255 | YES |  | varchar
|  teams | team_lead_login_id | character varying | 25 | YES |  | varchar
|  teams | team_lead_mls_id | character varying | 25 | YES |  | varchar
|  teams | team_lead_national_association_id | character varying | 25 | YES |  | varchar
|  teams | team_lead_state_license | character varying | 50 | YES |  | varchar
|  teams | team_lead_state_license_state | character varying | 2 | YES |  | varchar
|  teams | team_mobile_phone | character varying | 16 | YES |  | varchar
|  teams | team_name | character varying | 50 | YES |  | varchar
|  teams | team_office_phone | character varying | 16 | YES |  | varchar
|  teams | team_office_phone_ext | character varying | 10 | YES |  | varchar
|  teams | team_postal_code | character varying | 10 | YES |  | varchar
|  teams | team_postal_code_plus4 | character varying | 4 | YES |  | varchar
|  teams | team_preferred_phone | character varying | 16 | YES |  | varchar
|  teams | team_preferred_phone_ext | character varying | 10 | YES |  | varchar
|  teams | teams_social_media | jsonb |  | YES |  | jsonb
|  teams | team_state_or_province | character varying | 2 | YES |  | varchar
|  teams | team_status | character varying | 25 | YES |  | varchar
|  teams | team_toll_free_phone | character varying | 16 | YES |  | varchar
|  teams | team_voice_mail | character varying | 16 | YES |  | varchar
|  teams | team_voice_mail_ext | character varying | 10 | YES |  | varchar
|  teams | created_at | timestamp with time zone |  | YES | now() | timestamptz
|  teams | updated_at | timestamp with time zone |  | YES | now() | timestamptz
|  transaction_management | id | bigint |  | NO | nextval('transaction_management_id_seq'::regclass) | int8
|  transaction_management | mls_id | integer |  | NO |  | int4
|  transaction_management | transaction_id | character varying | 255 | YES |  | varchar
|  transaction_management | transaction_key | character varying | 255 | YES |  | varchar
|  transaction_management | transaction_type | character varying | 50 | YES |  | varchar
|  transaction_management | modification_timestamp | timestamp with time zone |  | YES |  | timestamptz
|  transaction_management | created_at | timestamp with time zone |  | YES | now() | timestamptz
|  transaction_management | updated_at | timestamp with time zone |  | YES | now() | timestamptz
| 

---

## 3. Indexes

| Index Name | Table | Definition |
|---|---|---|
|  association_pkey | association | 
|  idx_association_association_key | association | 
|  idx_association_executive_officer_member_key | association | 
|  idx_association_mls_id | association | 
|  idx_association_originating_system_association_key | association | 
|  idx_association_source_system_association_key | association | 
|  caravan_pkey | caravan | 
|  idx_caravan_caravan_key | caravan | 
|  idx_caravan_caravan_organizer_key | caravan | 
|  idx_caravan_mls_id | caravan | 
|  idx_caravan_originating_system_key | caravan | 
|  idx_caravan_source_system_key | caravan | 
|  caravan_stop_pkey | caravan_stop | 
|  idx_caravan_stop_caravan_key | caravan_stop | 
|  idx_caravan_stop_caravan_stop_key | caravan_stop | 
|  idx_caravan_stop_mls_id | caravan_stop | 
|  idx_caravan_stop_originating_system_key | caravan_stop | 
|  idx_caravan_stop_source_system_key | caravan_stop | 
|  idx_caravan_stop_stop_key | caravan_stop | 
|  idx_caravan_stop_stop_showing_agent_key | caravan_stop | 
|  contact_listing_notes_pkey | contact_listing_notes | 
|  idx_contact_listing_notes_contact_key | contact_listing_notes | 
|  idx_contact_listing_notes_contact_listing_notes_key | contact_listing_notes | 
|  idx_contact_listing_notes_listing_key | contact_listing_notes | 
|  idx_contact_listing_notes_mls_id | contact_listing_notes | 
|  contact_listings_pkey | contact_listings | 
|  idx_contact_listings_contact_key | contact_listings | 
|  idx_contact_listings_contact_listings_key | contact_listings | 
|  idx_contact_listings_listing_key | contact_listings | 
|  idx_contact_listings_mls_id | contact_listings | 
|  contacts_pkey | contacts | 
|  idx_contacts_contact_key | contacts | 
|  idx_contacts_mls_id | contacts | 
|  idx_contacts_originating_system_contact_key | contacts | 
|  idx_contacts_owner_member_key | contacts | 
|  idx_contacts_source_system_contact_key | contacts | 
|  entity_event_pkey | entity_event | 
|  idx_entity_event_mls_id | entity_event | 
|  idx_entity_event_resource_record_key | entity_event | 
|  field_pkey | field | 
|  idx_field_field_key | field | 
|  idx_field_mls_id | field | 
|  history_transactional_pkey | history_transactional | 
|  idx_history_transactional_changed_by_member_key | history_transactional | 
|  idx_history_transactional_field_key | history_transactional | 
|  idx_history_transactional_history_transactional_key | history_transactional | 
|  idx_history_transactional_mls_id | history_transactional | 
|  idx_history_transactional_originating_system_history_key | history_transactional | 
|  idx_history_transactional_resource_record_key | history_transactional | 
|  idx_history_transactional_source_system_history_key | history_transactional | 
|  history_transactional_actris_changed_by_member_key_idx | history_transactional_actris | 
|  history_transactional_actris_field_key_idx | history_transactional_actris | 
|  history_transactional_actris_history_transactional_key_idx | history_transactional_actris | 
|  history_transactional_actris_mls_id_idx | history_transactional_actris | 
|  history_transactional_actris_originating_system_history_key_idx | history_transactional_actris | 
|  history_transactional_actris_pkey | history_transactional_actris | 
|  history_transactional_actris_resource_record_key_idx | history_transactional_actris | 
|  history_transactional_actris_source_system_history_key_idx | history_transactional_actris | 
|  history_transactional_mred_changed_by_member_key_idx | history_transactional_mred | 
|  history_transactional_mred_field_key_idx | history_transactional_mred | 
|  history_transactional_mred_history_transactional_key_idx | history_transactional_mred | 
|  history_transactional_mred_mls_id_idx | history_transactional_mred | 
|  history_transactional_mred_originating_system_history_key_idx | history_transactional_mred | 
|  history_transactional_mred_pkey | history_transactional_mred | 
|  history_transactional_mred_resource_record_key_idx | history_transactional_mred | 
|  history_transactional_mred_source_system_history_key_idx | history_transactional_mred | 
|  history_transactional_ntreis_changed_by_member_key_idx | history_transactional_ntreis | 
|  history_transactional_ntreis_field_key_idx | history_transactional_ntreis | 
|  history_transactional_ntreis_history_transactional_key_idx | history_transactional_ntreis | 
|  history_transactional_ntreis_mls_id_idx | history_transactional_ntreis | 
|  history_transactional_ntreis_originating_system_history_key_idx | history_transactional_ntreis | 
|  history_transactional_ntreis_pkey | history_transactional_ntreis | 
|  history_transactional_ntreis_resource_record_key_idx | history_transactional_ntreis | 
|  history_transactional_ntreis_source_system_history_key_idx | history_transactional_ntreis | 
|  idx_internet_tracking_actor_key | internet_tracking | 
|  idx_internet_tracking_event_key | internet_tracking | 
|  idx_internet_tracking_mls_id | internet_tracking | 
|  idx_internet_tracking_object_key | internet_tracking | 
|  idx_internet_tracking_originating_system_actor_key | internet_tracking | 
|  idx_internet_tracking_originating_system_event_key | internet_tracking | 
|  idx_internet_tracking_originating_system_object_key | internet_tracking | 
|  idx_internet_tracking_source_system_actor_key | internet_tracking | 
|  idx_internet_tracking_source_system_event_key | internet_tracking | 
|  idx_internet_tracking_source_system_object_key | internet_tracking | 
|  internet_tracking_pkey | internet_tracking | 
|  idx_internet_tracking_summary_internet_tracking_summary_key | internet_tracking_summary | 
|  idx_internet_tracking_summary_mls_id | internet_tracking_summary | 
|  internet_tracking_summary_pkey | internet_tracking_summary | 
|  idx_lock_or_box_listing_key | lock_or_box | 
|  idx_lock_or_box_lock_or_box_key | lock_or_box | 
|  idx_lock_or_box_lock_or_box_originating_system_key | lock_or_box | 
|  idx_lock_or_box_lock_or_box_source_system_key | lock_or_box | 
|  idx_lock_or_box_mls_id | lock_or_box | 
|  lock_or_box_pkey | lock_or_box | 
|  idx_lookup_lookup_key | lookup | 
|  idx_lookup_mls_id | lookup | 
|  lookup_pkey | lookup | 
|  idx_media_changed_by_member_key | media | 
|  idx_media_image_embedding | media | 
|  idx_media_media_key | media | 
|  idx_media_mls_id | media | 
|  idx_media_originating_system_media_key | media | 
|  idx_media_originating_system_resource_record_key | media | 
|  idx_media_resource_record_key | media | 
|  idx_media_source_system_media_key | media | 
|  idx_media_source_system_resource_record_key | media | 
|  media_pkey | media | 
|  media_actris_changed_by_member_key_idx | media_actris | 
|  media_actris_image_embedding_idx | media_actris | 
|  media_actris_media_key_idx | media_actris | 
|  media_actris_mls_id_idx | media_actris | 
|  media_actris_originating_system_media_key_idx | media_actris | 
|  media_actris_originating_system_resource_record_key_idx | media_actris | 
|  media_actris_pkey | media_actris | 
|  media_actris_resource_record_key_idx | media_actris | 
|  media_actris_source_system_media_key_idx | media_actris | 
|  media_actris_source_system_resource_record_key_idx | media_actris | 
|  media_mred_changed_by_member_key_idx | media_mred | 
|  media_mred_image_embedding_idx | media_mred | 
|  media_mred_media_key_idx | media_mred | 
|  media_mred_mls_id_idx | media_mred | 
|  media_mred_originating_system_media_key_idx | media_mred | 
|  media_mred_originating_system_resource_record_key_idx | media_mred | 
|  media_mred_pkey | media_mred | 
|  media_mred_resource_record_key_idx | media_mred | 
|  media_mred_source_system_media_key_idx | media_mred | 
|  media_mred_source_system_resource_record_key_idx | media_mred | 
|  media_ntreis_changed_by_member_key_idx | media_ntreis | 
|  media_ntreis_image_embedding_idx | media_ntreis | 
|  media_ntreis_media_key_idx | media_ntreis | 
|  media_ntreis_mls_id_idx | media_ntreis | 
|  media_ntreis_originating_system_media_key_idx | media_ntreis | 
|  media_ntreis_originating_system_resource_record_key_idx | media_ntreis | 
|  media_ntreis_pkey | media_ntreis | 
|  media_ntreis_resource_record_key_idx | media_ntreis | 
|  media_ntreis_source_system_media_key_idx | media_ntreis | 
|  media_ntreis_source_system_resource_record_key_idx | media_ntreis | 
|  idx_member_member_key | member | 
|  idx_member_mls_id | member | 
|  idx_member_office_key | member | 
|  idx_member_originating_system_member_key | member | 
|  idx_member_source_system_member_key | member | 
|  member_pkey | member | 
|  member_actris_member_key_idx | member_actris | 
|  member_actris_mls_id_idx | member_actris | 
|  member_actris_office_key_idx | member_actris | 
|  member_actris_originating_system_member_key_idx | member_actris | 
|  member_actris_pkey | member_actris | 
|  member_actris_source_system_member_key_idx | member_actris | 
|  idx_member_association_association_key | member_association | 
|  idx_member_association_member_key | member_association | 
|  idx_member_association_mls_id | member_association | 
|  idx_member_association_originating_system_member_key | member_association | 
|  idx_member_association_source_system_member_key | member_association | 
|  member_association_pkey | member_association | 
|  member_mred_member_key_idx | member_mred | 
|  member_mred_mls_id_idx | member_mred | 
|  member_mred_office_key_idx | member_mred | 
|  member_mred_originating_system_member_key_idx | member_mred | 
|  member_mred_pkey | member_mred | 
|  member_mred_source_system_member_key_idx | member_mred | 
|  member_ntreis_member_key_idx | member_ntreis | 
|  member_ntreis_mls_id_idx | member_ntreis | 
|  member_ntreis_office_key_idx | member_ntreis | 
|  member_ntreis_originating_system_member_key_idx | member_ntreis | 
|  member_ntreis_pkey | member_ntreis | 
|  member_ntreis_source_system_member_key_idx | member_ntreis | 
|  idx_member_state_license_member_key | member_state_license | 
|  idx_member_state_license_member_state_license_key | member_state_license | 
|  idx_member_state_license_mls_id | member_state_license | 
|  member_state_license_pkey | member_state_license | 
|  mls_name_key | mls | 
|  mls_pkey | mls | 
|  mls_short_name_key | mls | 
|  idx_office_billing_office_key | office | 
|  idx_office_main_office_key | office | 
|  idx_office_mls_id | office | 
|  idx_office_office_broker_key | office | 
|  idx_office_office_key | office | 
|  idx_office_office_manager_key | office | 
|  idx_office_originating_system_office_key | office | 
|  idx_office_source_system_office_key | office | 
|  office_pkey | office | 
|  idx_office_association_association_key | office_association | 
|  idx_office_association_mls_id | office_association | 
|  idx_office_association_office_key | office_association | 
|  idx_office_association_originating_system_member_key | office_association | 
|  idx_office_association_source_system_member_key | office_association | 
|  office_association_pkey | office_association | 
|  idx_office_corporate_license_mls_id | office_corporate_license | 
|  idx_office_corporate_license_office_corporate_license_key | office_corporate_license | 
|  idx_office_corporate_license_office_key | office_corporate_license | 
|  office_corporate_license_pkey | office_corporate_license | 
|  idx_open_house_listing_key | open_house | 
|  idx_open_house_mls_id | open_house | 
|  idx_open_house_open_house_key | open_house | 
|  idx_open_house_originating_system_key | open_house | 
|  idx_open_house_showing_agent_key | open_house | 
|  idx_open_house_source_system_key | open_house | 
|  open_house_pkey | open_house | 
|  idx_other_phone_mls_id | other_phone | 
|  idx_other_phone_other_phone_key | other_phone | 
|  idx_other_phone_resource_record_key | other_phone | 
|  other_phone_pkey | other_phone | 
|  idx_ouid_changed_by_member_key | ouid | 
|  idx_ouid_mls_id | ouid | 
|  idx_ouid_organization_aor_ouid_key | ouid | 
|  idx_ouid_organization_unique_id_key | ouid | 
|  ouid_pkey | ouid | 
|  idx_property_buyer_agent_key | property | 
|  idx_property_buyer_office_key | property | 
|  idx_property_buyer_team_key | property | 
|  idx_property_co_buyer_agent_key | property | 
|  idx_property_co_buyer_office_key | property | 
|  idx_property_co_list_agent_key | property | 
|  idx_property_co_list_office_key | property | 
|  idx_property_desc_embedding | property | 
|  idx_property_list_agent_key | property | 
|  idx_property_list_office_key | property | 
|  idx_property_list_team_key | property | 
|  idx_property_listing_key | property | 
|  idx_property_mls_id | property | 
|  idx_property_originating_system_key | property | 
|  idx_property_source_system_key | property | 
|  property_pkey | property | 
|  property_actris_buyer_agent_key_idx | property_actris | 
|  property_actris_buyer_office_key_idx | property_actris | 
|  property_actris_buyer_team_key_idx | property_actris | 
|  property_actris_co_buyer_agent_key_idx | property_actris | 
|  property_actris_co_buyer_office_key_idx | property_actris | 
|  property_actris_co_list_agent_key_idx | property_actris | 
|  property_actris_co_list_office_key_idx | property_actris | 
|  property_actris_description_embedding_idx | property_actris | 
|  property_actris_list_agent_key_idx | property_actris | 
|  property_actris_list_office_key_idx | property_actris | 
|  property_actris_list_team_key_idx | property_actris | 
|  property_actris_listing_key_idx | property_actris | 
|  property_actris_mls_id_idx | property_actris | 
|  property_actris_originating_system_key_idx | property_actris | 
|  property_actris_pkey | property_actris | 
|  property_actris_source_system_key_idx | property_actris | 
|  idx_property_green_verification_green_building_verification_key | property_green_verification | 
|  idx_property_green_verification_listing_key | property_green_verification | 
|  idx_property_green_verification_mls_id | property_green_verification | 
|  property_green_verification_pkey | property_green_verification | 
|  property_mred_buyer_agent_key_idx | property_mred | 
|  property_mred_buyer_office_key_idx | property_mred | 
|  property_mred_buyer_team_key_idx | property_mred | 
|  property_mred_co_buyer_agent_key_idx | property_mred | 
|  property_mred_co_buyer_office_key_idx | property_mred | 
|  property_mred_co_list_agent_key_idx | property_mred | 
|  property_mred_co_list_office_key_idx | property_mred | 
|  property_mred_description_embedding_idx | property_mred | 
|  property_mred_list_agent_key_idx | property_mred | 
|  property_mred_list_office_key_idx | property_mred | 
|  property_mred_list_team_key_idx | property_mred | 
|  property_mred_listing_key_idx | property_mred | 
|  property_mred_mls_id_idx | property_mred | 
|  property_mred_originating_system_key_idx | property_mred | 
|  property_mred_pkey | property_mred | 
|  property_mred_source_system_key_idx | property_mred | 
|  property_ntreis_buyer_agent_key_idx | property_ntreis | 
|  property_ntreis_buyer_office_key_idx | property_ntreis | 
|  property_ntreis_buyer_team_key_idx | property_ntreis | 
|  property_ntreis_co_buyer_agent_key_idx | property_ntreis | 
|  property_ntreis_co_buyer_office_key_idx | property_ntreis | 
|  property_ntreis_co_list_agent_key_idx | property_ntreis | 
|  property_ntreis_co_list_office_key_idx | property_ntreis | 
|  property_ntreis_description_embedding_idx | property_ntreis | 
|  property_ntreis_list_agent_key_idx | property_ntreis | 
|  property_ntreis_list_office_key_idx | property_ntreis | 
|  property_ntreis_list_team_key_idx | property_ntreis | 
|  property_ntreis_listing_key_idx | property_ntreis | 
|  property_ntreis_mls_id_idx | property_ntreis | 
|  property_ntreis_originating_system_key_idx | property_ntreis | 
|  property_ntreis_pkey | property_ntreis | 
|  property_ntreis_source_system_key_idx | property_ntreis | 
|  idx_property_power_production_listing_key | property_power_production | 
|  idx_property_power_production_mls_id | property_power_production | 
|  idx_property_power_production_power_production_key | property_power_production | 
|  property_power_production_pkey | property_power_production | 
|  idx_property_power_storage_mls_id | property_power_storage | 
|  idx_property_power_storage_power_storage_key | property_power_storage | 
|  property_power_storage_pkey | property_power_storage | 
|  idx_property_rooms_listing_key | property_rooms | 
|  idx_property_rooms_mls_id | property_rooms | 
|  idx_property_rooms_room_key | property_rooms | 
|  property_rooms_pkey | property_rooms | 
|  idx_property_unit_types_listing_key | property_unit_types | 
|  idx_property_unit_types_mls_id | property_unit_types | 
|  idx_property_unit_types_unit_type_key | property_unit_types | 
|  property_unit_types_pkey | property_unit_types | 
|  idx_prospecting_contact_key | prospecting | 
|  idx_prospecting_mls_id | prospecting | 
|  idx_prospecting_owner_member_key | prospecting | 
|  idx_prospecting_prospecting_key | prospecting | 
|  idx_prospecting_saved_search_key | prospecting | 
|  prospecting_pkey | prospecting | 
|  idx_queue_mls_id | queue | 
|  idx_queue_originating_system_queue_key | queue | 
|  idx_queue_queue_transaction_key | queue | 
|  idx_queue_resource_record_key | queue | 
|  idx_queue_source_system_queue_key | queue | 
|  queue_pkey | queue | 
|  idx_reso_lookups_name | reso_lookups | 
|  reso_lookups_lookup_name_standard_value_key | reso_lookups | 
|  reso_lookups_pkey | reso_lookups | 
|  idx_rules_field_key | rules | 
|  idx_rules_mls_id | rules | 
|  idx_rules_originating_system_rule_key | rules | 
|  idx_rules_rule_key | rules | 
|  idx_rules_source_system_history_key | rules | 
|  rules_pkey | rules | 
|  idx_saved_search_member_key | saved_search | 
|  idx_saved_search_mls_id | saved_search | 
|  idx_saved_search_originating_system_key | saved_search | 
|  idx_saved_search_originating_system_member_key | saved_search | 
|  idx_saved_search_saved_search_key | saved_search | 
|  idx_saved_search_source_system_key | saved_search | 
|  saved_search_pkey | saved_search | 
|  idx_showing_listing_key | showing | 
|  idx_showing_mls_id | showing | 
|  idx_showing_originating_system_agent_key | showing | 
|  idx_showing_originating_system_listing_key | showing | 
|  idx_showing_originating_system_showing_key | showing | 
|  idx_showing_showing_agent_key | showing | 
|  idx_showing_showing_key | showing | 
|  idx_showing_source_system_agent_key | showing | 
|  idx_showing_source_system_listing_key | showing | 
|  idx_showing_source_system_showing_key | showing | 
|  showing_pkey | showing | 
|  idx_showing_appointment_mls_id | showing_appointment | 
|  idx_showing_appointment_showing_agent_key | showing_appointment | 
|  idx_showing_appointment_showing_appointment_key | showing_appointment | 
|  idx_showing_appointment_showing_key | showing_appointment | 
|  showing_appointment_pkey | showing_appointment | 
|  idx_showing_availability_mls_id | showing_availability | 
|  idx_showing_availability_showing_availability_key | showing_availability | 
|  idx_showing_availability_showing_key | showing_availability | 
|  showing_availability_pkey | showing_availability | 
|  idx_showing_request_mls_id | showing_request | 
|  idx_showing_request_showing_agent_key | showing_request | 
|  idx_showing_request_showing_key | showing_request | 
|  idx_showing_request_showing_request_key | showing_request | 
|  showing_request_pkey | showing_request | 
|  idx_social_media_mls_id | social_media | 
|  idx_social_media_resource_record_key | social_media | 
|  idx_social_media_social_media_key | social_media | 
|  social_media_pkey | social_media | 
|  idx_team_members_member_key | team_members | 
|  idx_team_members_mls_id | team_members | 
|  idx_team_members_originating_system_key | team_members | 
|  idx_team_members_source_system_key | team_members | 
|  idx_team_members_team_key | team_members | 
|  idx_team_members_team_member_key | team_members | 
|  team_members_pkey | team_members | 
|  idx_teams_mls_id | teams | 
|  idx_teams_originating_system_key | teams | 
|  idx_teams_source_system_key | teams | 
|  idx_teams_team_key | teams | 
|  idx_teams_team_lead_key | teams | 
|  teams_pkey | teams | 
|  idx_transaction_management_mls_id | transaction_management | 
|  idx_transaction_management_transaction_key | transaction_management | 
|  transaction_management_pkey | transaction_management | 
| 

---

## 4. Foreign Keys

| Table | Column | References | Foreign Column |
|---|---|---|---|
| 

---

## 5. Vector & Embedding Columns

| Table | Column | Type |
|---|---|---|
|  media | image_embedding | vector
|  media_actris | image_embedding | vector
|  media_mred | image_embedding | vector
|  media_ntreis | image_embedding | vector
|  property | description_embedding | vector
|  property_actris | description_embedding | vector
|  property_mred | description_embedding | vector
|  property_ntreis | description_embedding | vector
| 

---

## 6. Row Counts

| Table | Row Count |
|---|---|
|  property_mred | 57820
|  property_ntreis | 50000
|  media_ntreis | 50000
|  media_mred | 47820
|  property_actris | 20000
|  media_actris | 20000
|  reso_lookups | 3582
|  mls | 3
|  lookup | 0
|  teams | 0
|  association | 0
|  property_unit_types | 0
|  showing_availability | 0
|  contacts | 0
|  member_state_license | 0
|  team_members | 0
|  field | 0
|  property_power_production | 0
|  saved_search | 0
|  rules | 0
|  media | 0
|  internet_tracking | 0
|  property_rooms | 0
|  property_power_storage | 0
|  showing | 0
|  queue | 0
|  open_house | 0
|  member_ntreis | 0
|  contact_listing_notes | 0
|  caravan_stop | 0
|  showing_request | 0
|  internet_tracking_summary | 0
|  property | 0
|  member_association | 0
|  history_transactional_ntreis | 0
|  history_transactional_mred | 0
|  member_mred | 0
|  member_actris | 0
|  entity_event | 0
|  property_green_verification | 0
|  transaction_management | 0
|  history_transactional | 0
|  caravan | 0
|  office_association | 0
|  showing_appointment | 0
|  contact_listings | 0
|  member | 0
|  office_corporate_license | 0
|  prospecting | 0
|  lock_or_box | 0
|  social_media | 0
|  ouid | 0
|  office | 0
|  history_transactional_actris | 0
|  other_phone | 0
| 

