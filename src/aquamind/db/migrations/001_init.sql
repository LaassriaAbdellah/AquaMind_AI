CREATE EXTENSION IF NOT EXISTS postgis;

CREATE TABLE zone (
    zone_id     text PRIMARY KEY,
    kind        text NOT NULL CHECK (kind IN ('point', 'cell')),
    basin_share double precision CHECK (basin_share BETWEEN 0 AND 1),
    geom        geometry(Geometry, 4326) NOT NULL CHECK (ST_IsValid(geom))
);
CREATE INDEX zone_geom_idx ON zone USING gist (geom);

CREATE TABLE source (
    source_id text PRIMARY KEY,
    url       text,
    license   text
);

CREATE TABLE drought_monthly (
    zone_id        text NOT NULL REFERENCES zone,
    month          date NOT NULL CHECK (extract(day FROM month) = 1),
    rain_mm        double precision CHECK (rain_mm >= 0),
    rain_3m_mm     double precision CHECK (rain_3m_mm >= 0),
    spi3           double precision,
    quality_flag   text NOT NULL,
    calibration_id text,
    PRIMARY KEY (zone_id, month)
);
CREATE INDEX drought_month_idx ON drought_monthly (month);

CREATE TABLE dam_observation (
    dam_id       text NOT NULL,
    date         date NOT NULL,
    capacity_mm3 double precision CHECK (capacity_mm3 > 0),
    reserve_mm3  double precision CHECK (reserve_mm3 >= 0),
    fill_pct     double precision,
    quality_flag text NOT NULL,
    source_file  text NOT NULL,
    PRIMARY KEY (dam_id, date)
);
CREATE INDEX dam_date_idx ON dam_observation (date);

CREATE TABLE forecast (
    zone_id            text NOT NULL REFERENCES zone,
    target_month       date NOT NULL,
    model_version      text NOT NULL,
    nominal_issue_date date NOT NULL,
    spi3_pred          double precision NOT NULL,
    observed_spi3      double precision,
    kind               text NOT NULL CHECK (kind = 'retrospective_prediction'),
    PRIMARY KEY (zone_id, target_month, model_version)
);
