-- The exact API record and its file order, so both data sources answer alike.
ALTER TABLE source          ADD COLUMN ord integer, ADD COLUMN record jsonb;
ALTER TABLE drought_monthly ADD COLUMN ord integer, ADD COLUMN record jsonb;
ALTER TABLE dam_observation ADD COLUMN ord integer, ADD COLUMN record jsonb;
ALTER TABLE forecast        ADD COLUMN ord integer, ADD COLUMN record jsonb;
