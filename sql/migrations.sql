-- =========================================
-- Sellers table
-- =========================================
CREATE TABLE sellers (
    seller_id TEXT PRIMARY KEY,                     -- kd_penyedia_v6_seller_id

    kd_penyedia_sikap TEXT,
    nama_penyedia TEXT,
    alamat_penyedia TEXT,
    email TEXT,
    telepon TEXT,
    npwp_penyedia TEXT,

    -- List values stored as array
    kbli_id   TEXT[],
    kbli_name TEXT[],

    bentuk_usaha    TEXT,                           -- PERUSAHAAN_TERBATAS
    jenis_perusahaan TEXT,                          -- PUSAT
    status_aktif    TEXT,                           -- active
    nib             TEXT,
    status_umkk     INTEGER,

    -- Store raw XML response from API
    response_api XML,

    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- =========================================
-- Master Alkes Application
-- =========================================
CREATE TABLE master_alkes_application (
    nomor_kfa TEXT PRIMARY KEY,                     -- nomor kfa

    nama_produk   TEXT,                             -- nama Produk
    status        TEXT,                             -- status
    updated_at    TIMESTAMPTZ,                      -- updatedAt
    reason        TEXT,                             -- reason

    external_id   UUID UNIQUE,                      -- external_id -> uuid (linked to detail_application.id)

    tipe_penyedia    TEXT,                          -- tipe Penyedia
    nama_perusahaan  TEXT,                          -- nama Perusahaan
    npwp             TEXT,                          -- npwp

    brand_status       TEXT,                        -- brand status
    approval_by_user_id    UUID,                    -- approval by user id
    approval_by_persona_id UUID,                    -- approval by persona id
    approval_at           TIMESTAMPTZ,              -- approval at

    seller_id TEXT REFERENCES sellers(seller_id)
        ON UPDATE CASCADE
        ON DELETE SET NULL,

    -- Reminder email counter
    reminder_email_count INTEGER NOT NULL DEFAULT 0,

    -- Store raw JSON API response
    response_api JSONB,

    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- =========================================
-- Detail Application
-- =========================================
CREATE TABLE detail_application (
    id UUID PRIMARY KEY,                            -- external_id dari master_alkes_application

    kategori_level_1 TEXT,
    type            TEXT,
    product_type    TEXT,

    has_vat          BOOLEAN,
    curation_enabled BOOLEAN,

    ppn_percentage          NUMERIC(5,2),           -- contoh: 11.00
    is_active               BOOLEAN,
    kbli                    TEXT,                   -- single KBLI code
    allowed_ppn_percentage  NUMERIC(5,2),

    kfa_number  TEXT,                               -- link to nomor_kfa (optional, no FK by design)

    -- Store raw JSON API response
    response_api JSONB,

    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),

    CONSTRAINT fk_detail_application_master
        FOREIGN KEY (id)
        REFERENCES master_alkes_application(external_id)
        ON UPDATE CASCADE
        ON DELETE CASCADE
);

