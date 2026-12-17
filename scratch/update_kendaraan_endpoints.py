import urllib.request
import json

base_url = 'http://94.237.69.119:8081/api/api-builder'

def update_endpoint(ep_id, modifier_fn):
    req = urllib.request.Request(f'{base_url}/{ep_id}')
    with urllib.request.urlopen(req) as resp:
        ep = json.loads(resp.read().decode('utf-8'))
    
    modifier_fn(ep)
    
    put_req = urllib.request.Request(
        f'{base_url}/{ep_id}',
        data=json.dumps(ep).encode('utf-8'),
        headers={'Content-Type': 'application/json'},
        method='PUT'
    )
    with urllib.request.urlopen(put_req) as put_resp:
        print(f"Updated {ep['name']} ({ep_id}): HTTP {put_resp.status}")

# 1. GET /kim3/kendaraan (3bd72b98-f6f2-4291-a191-f5ff81aeea4b)
def mod_get_kendaraan(ep):
    ep['sqlQuery'] = """SELECT 
    mu.id,
    mu.policeno AS no_polisi,
    m.id AS member_id,
    m.membername AS nama_perusahaan,
    m.membername AS nama_pemilik,
    COALESCE(mu.type, mu.model, 'Truk') AS jenis_armada,
    mu.merk,
    mu.model,
    mu.type,
    mu.year AS tahun,
    mu.chassisno AS no_rangka,
    mu.machineno AS no_mesin,
    mu.no_inventaris,
    mu.unit_name,
    mu.expired,
    mu.expired AS masa_berlaku_asuransi,
    mu.note,
    mu.description,
    mu.active AS status_aktif,
    k.foto_kendaraan
FROM sch_pos.tbl_member_unit mu
JOIN sch_pos.tbl_member m ON mu.memberid = m.id
LEFT JOIN sch_fleet.kendaraan k ON REPLACE(UPPER(k.no_polisi), ' ', '') = REPLACE(UPPER(mu.policeno), ' ', '')
WHERE (:sys_role != 'Customer_Fleet' OR m.member_fleet_id = CAST(NULLIF(:sys_user, '') AS integer)
       OR (
           (LENGTH(REGEXP_REPLACE(COALESCE(m.mobilenumber, ''), '[^0-9]', '', 'g')) >= 8
            AND REGEXP_REPLACE(COALESCE(m.mobilenumber, ''), '[^0-9]', '', 'g') = (SELECT REGEXP_REPLACE(COALESCE(no_telepon, ''), '[^0-9]', '', 'g') FROM sch_fleet.pengguna WHERE id = CAST(NULLIF(:sys_user, '') AS integer)))
           OR LOWER(TRIM(m.membername)) = (SELECT LOWER(TRIM(nama_lengkap)) FROM sch_fleet.pengguna WHERE id = CAST(NULLIF(:sys_user, '') AS integer))
       ))
  AND mu.active IS NOT FALSE
  AND (COALESCE(CAST(:q AS text),'') = '' 
       OR REPLACE(mu.policeno, ' ', '') ILIKE '%' || REPLACE(COALESCE(CAST(:q AS text),''), ' ', '') || '%' 
       OR COALESCE(mu.merk,'') ILIKE '%' || COALESCE(CAST(:q AS text),'') || '%' 
       OR COALESCE(mu.model,'') ILIKE '%' || COALESCE(CAST(:q AS text),'') || '%' 
       OR COALESCE(mu.type,'') ILIKE '%' || COALESCE(CAST(:q AS text),'') || '%'
       OR COALESCE(mu.no_inventaris,'') ILIKE '%' || COALESCE(CAST(:q AS text),'') || '%'
       OR COALESCE(mu.unit_name,'') ILIKE '%' || COALESCE(CAST(:q AS text),'') || '%') 
ORDER BY mu.policeno;"""

# 2. POST /kim3/kendaraan-tambah (ffb26016-6244-4fc6-bb48-cac7658297cd)
def mod_tambah_kendaraan(ep):
    ep['parameters'] = json.dumps([
        {"name": "no_polisi", "type": "string", "required": True},
        {"name": "merk", "type": "string", "required": False},
        {"name": "model", "type": "string", "required": False},
        {"name": "type", "type": "string", "required": False},
        {"name": "tahun", "type": "integer", "required": False},
        {"name": "no_rangka", "type": "string", "required": False},
        {"name": "no_mesin", "type": "string", "required": False},
        {"name": "no_inventaris", "type": "string", "required": False},
        {"name": "unit_name", "type": "string", "required": False},
        {"name": "expired", "type": "string", "required": False},
        {"name": "note", "type": "string", "required": False},
        {"name": "description", "type": "string", "required": False},
        {"name": "foto_kendaraan", "type": "string", "required": False},
        {"name": "foto_kendaraan_base64_data", "type": "string", "required": False},
        {"name": "jenis_armada", "type": "string", "required": False},
        {"name": "asuransi", "type": "string", "required": False},
        {"name": "masa_berlaku_asuransi", "type": "string", "required": False}
    ])
    ep['sqlQuery'] = """WITH resolved_member AS (
    SELECT m.id AS member_id, m.membername
    FROM sch_pos.tbl_member m
    WHERE m.member_fleet_id = CAST(NULLIF(:sys_user, '') AS integer)
       OR (
           (LENGTH(REGEXP_REPLACE(COALESCE(m.mobilenumber, ''), '[^0-9]', '', 'g')) >= 8
            AND REGEXP_REPLACE(COALESCE(m.mobilenumber, ''), '[^0-9]', '', 'g') = (SELECT REGEXP_REPLACE(COALESCE(no_telepon, ''), '[^0-9]', '', 'g') FROM sch_fleet.pengguna WHERE id = CAST(NULLIF(:sys_user, '') AS integer)))
           OR LOWER(TRIM(m.membername)) = (SELECT LOWER(TRIM(nama_lengkap)) FROM sch_fleet.pengguna WHERE id = CAST(NULLIF(:sys_user, '') AS integer))
       )
    ORDER BY (CASE WHEN m.member_fleet_id = CAST(NULLIF(:sys_user, '') AS integer) THEN 1 ELSE 2 END) ASC, m.id DESC
    LIMIT 1
),
inserted_fleet_foto AS (
    INSERT INTO sch_fleet.kendaraan (
        no_polisi, id_pelanggan, nama_pemilik, jenis_armada, merk, model, tahun, 
        no_rangka, no_mesin, foto_kendaraan, status_aktif, input_by, input_date
    )
    SELECT 
        UPPER(TRIM(CAST(:no_polisi AS text))),
        CAST(NULLIF(:sys_user, '') AS integer),
        rm.membername,
        COALESCE(NULLIF(TRIM(CAST(:type AS text)), ''), NULLIF(TRIM(CAST(:model AS text)), ''), NULLIF(TRIM(CAST(:jenis_armada AS text)), ''), 'Truk'),
        NULLIF(TRIM(CAST(:merk AS text)), ''),
        NULLIF(TRIM(CAST(:model AS text)), ''),
        :tahun,
        NULLIF(TRIM(CAST(:no_rangka AS text)), ''),
        NULLIF(TRIM(CAST(:no_mesin AS text)), ''),
        :foto_kendaraan_base64_data,
        true,
        :sys_user,
        NOW()
    FROM resolved_member rm
    ON CONFLICT (no_polisi) DO UPDATE SET
        foto_kendaraan = COALESCE(EXCLUDED.foto_kendaraan, sch_fleet.kendaraan.foto_kendaraan),
        id_pelanggan = COALESCE(EXCLUDED.id_pelanggan, sch_fleet.kendaraan.id_pelanggan),
        update_by = :sys_user,
        update_dt = NOW()
    RETURNING no_polisi, foto_kendaraan
),
inserted_unit AS (
    INSERT INTO sch_pos.tbl_member_unit (
        memberid, policeno, merk, model, type, year, chassisno, machineno,
        expired, no_inventaris, unit_name, note, description, active,
        created_from, createdby, createdat, modify_dt,
        brandid, modelid, typeid
    )
    SELECT 
        rm.member_id,
        UPPER(TRIM(CAST(:no_polisi AS text))),
        NULLIF(TRIM(CAST(:merk AS text)), ''),
        NULLIF(TRIM(CAST(:model AS text)), ''),
        COALESCE(NULLIF(TRIM(CAST(:type AS text)), ''), NULLIF(TRIM(CAST(:jenis_armada AS text)), '')),
        :tahun,
        NULLIF(TRIM(CAST(:no_rangka AS text)), ''),
        NULLIF(TRIM(CAST(:no_mesin AS text)), ''),
        COALESCE(NULLIF(TRIM(CAST(:expired AS text)), ''), NULLIF(TRIM(CAST(:masa_berlaku_asuransi AS text)), ''))::DATE,
        NULLIF(TRIM(CAST(:no_inventaris AS text)), ''),
        NULLIF(TRIM(CAST(:unit_name AS text)), ''),
        NULLIF(TRIM(CAST(:note AS text)), ''),
        NULLIF(TRIM(CAST(:description AS text)), ''),
        true,
        'FLEET_PORTAL',
        :sys_user,
        NOW(),
        NOW(),
        (SELECT id FROM sch_pos.tbl_member_asset_brand WHERE LOWER(TRIM(brandname)) = LOWER(TRIM(CAST(:merk AS text))) LIMIT 1),
        (SELECT id FROM sch_pos.tbl_member_asset_model WHERE LOWER(TRIM(modelname)) = LOWER(TRIM(CAST(:model AS text))) LIMIT 1),
        (SELECT id FROM sch_pos.tbl_member_asset_type WHERE LOWER(TRIM(typename)) = LOWER(TRIM(COALESCE(CAST(:type AS text), CAST(:jenis_armada AS text)))) LIMIT 1)
    FROM resolved_member rm
    ON CONFLICT (memberid, policeno) DO UPDATE SET
        merk = COALESCE(EXCLUDED.merk, sch_pos.tbl_member_unit.merk),
        model = COALESCE(EXCLUDED.model, sch_pos.tbl_member_unit.model),
        type = COALESCE(EXCLUDED.type, sch_pos.tbl_member_unit.type),
        year = COALESCE(EXCLUDED.year, sch_pos.tbl_member_unit.year),
        chassisno = COALESCE(EXCLUDED.chassisno, sch_pos.tbl_member_unit.chassisno),
        machineno = COALESCE(EXCLUDED.machineno, sch_pos.tbl_member_unit.machineno),
        expired = COALESCE(EXCLUDED.expired, sch_pos.tbl_member_unit.expired),
        no_inventaris = COALESCE(EXCLUDED.no_inventaris, sch_pos.tbl_member_unit.no_inventaris),
        unit_name = COALESCE(EXCLUDED.unit_name, sch_pos.tbl_member_unit.unit_name),
        note = COALESCE(EXCLUDED.note, sch_pos.tbl_member_unit.note),
        description = COALESCE(EXCLUDED.description, sch_pos.tbl_member_unit.description),
        active = true,
        updatedby = :sys_user,
        updatedat = NOW(),
        modify_dt = NOW()
    RETURNING *
)
SELECT 
    u.id, 
    u.policeno AS no_polisi, 
    u.memberid, 
    u.merk, 
    u.model, 
    u.type, 
    u.year AS tahun, 
    u.chassisno AS no_rangka, 
    u.machineno AS no_mesin, 
    u.no_inventaris, 
    u.unit_name, 
    u.expired, 
    u.note, 
    u.description, 
    u.active AS status_aktif,
    f.foto_kendaraan
FROM inserted_unit u
LEFT JOIN inserted_fleet_foto f ON UPPER(TRIM(f.no_polisi)) = UPPER(TRIM(u.policeno));"""

# 3. POST /kim3/kendaraan-update (573fabe62bdb0016bf1b2853ba9cefbe)
def mod_update_kendaraan(ep):
    ep['parameters'] = json.dumps([
        {"name": "no_polisi", "type": "string", "required": True},
        {"name": "merk", "type": "string", "required": False},
        {"name": "model", "type": "string", "required": False},
        {"name": "type", "type": "string", "required": False},
        {"name": "tahun", "type": "integer", "required": False},
        {"name": "no_rangka", "type": "string", "required": False},
        {"name": "no_mesin", "type": "string", "required": False},
        {"name": "no_inventaris", "type": "string", "required": False},
        {"name": "unit_name", "type": "string", "required": False},
        {"name": "expired", "type": "string", "required": False},
        {"name": "note", "type": "string", "required": False},
        {"name": "description", "type": "string", "required": False},
        {"name": "foto_kendaraan", "type": "string", "required": False},
        {"name": "foto_kendaraan_base64_data", "type": "string", "required": False},
        {"name": "jenis_armada", "type": "string", "required": False},
        {"name": "asuransi", "type": "string", "required": False},
        {"name": "masa_berlaku_asuransi", "type": "string", "required": False}
    ])
    ep['sqlQuery'] = """WITH resolved_member AS (
    SELECT m.id AS member_id, m.membername
    FROM sch_pos.tbl_member m
    WHERE m.member_fleet_id = CAST(NULLIF(:sys_user, '') AS integer)
       OR (
           (LENGTH(REGEXP_REPLACE(COALESCE(m.mobilenumber, ''), '[^0-9]', '', 'g')) >= 8
            AND REGEXP_REPLACE(COALESCE(m.mobilenumber, ''), '[^0-9]', '', 'g') = (SELECT REGEXP_REPLACE(COALESCE(no_telepon, ''), '[^0-9]', '', 'g') FROM sch_fleet.pengguna WHERE id = CAST(NULLIF(:sys_user, '') AS integer)))
           OR LOWER(TRIM(m.membername)) = (SELECT LOWER(TRIM(nama_lengkap)) FROM sch_fleet.pengguna WHERE id = CAST(NULLIF(:sys_user, '') AS integer))
       )
    ORDER BY (CASE WHEN m.member_fleet_id = CAST(NULLIF(:sys_user, '') AS integer) THEN 1 ELSE 2 END) ASC, m.id DESC
    LIMIT 1
),
updated_fleet_foto AS (
    INSERT INTO sch_fleet.kendaraan (
        no_polisi, id_pelanggan, nama_pemilik, jenis_armada, merk, model, tahun, 
        no_rangka, no_mesin, foto_kendaraan, status_aktif, input_by, input_date
    )
    SELECT 
        UPPER(TRIM(CAST(:no_polisi AS text))),
        CAST(NULLIF(:sys_user, '') AS integer),
        rm.membername,
        COALESCE(NULLIF(TRIM(CAST(:type AS text)), ''), NULLIF(TRIM(CAST(:model AS text)), ''), NULLIF(TRIM(CAST(:jenis_armada AS text)), ''), 'Truk'),
        NULLIF(TRIM(CAST(:merk AS text)), ''),
        NULLIF(TRIM(CAST(:model AS text)), ''),
        :tahun,
        NULLIF(TRIM(CAST(:no_rangka AS text)), ''),
        NULLIF(TRIM(CAST(:no_mesin AS text)), ''),
        :foto_kendaraan_base64_data,
        true,
        :sys_user,
        NOW()
    FROM resolved_member rm
    ON CONFLICT (no_polisi) DO UPDATE SET
        foto_kendaraan = COALESCE(:foto_kendaraan_base64_data, sch_fleet.kendaraan.foto_kendaraan),
        id_pelanggan = COALESCE(CAST(NULLIF(:sys_user, '') AS integer), sch_fleet.kendaraan.id_pelanggan),
        update_by = :sys_user,
        update_dt = NOW()
    RETURNING no_polisi, foto_kendaraan
),
updated_unit AS (
    UPDATE sch_pos.tbl_member_unit u SET
        merk = COALESCE(NULLIF(TRIM(CAST(:merk AS text)), ''), u.merk),
        model = COALESCE(NULLIF(TRIM(CAST(:model AS text)), ''), u.model),
        type = COALESCE(NULLIF(TRIM(CAST(:type AS text)), ''), NULLIF(TRIM(CAST(:jenis_armada AS text)), ''), u.type),
        year = COALESCE(:tahun, u.year),
        chassisno = COALESCE(NULLIF(TRIM(CAST(:no_rangka AS text)), ''), u.chassisno),
        machineno = COALESCE(NULLIF(TRIM(CAST(:no_mesin AS text)), ''), u.machineno),
        expired = COALESCE(NULLIF(TRIM(CAST(:expired AS text)), ''), NULLIF(TRIM(CAST(:masa_berlaku_asuransi AS text)), ''))::DATE,
        no_inventaris = COALESCE(NULLIF(TRIM(CAST(:no_inventaris AS text)), ''), u.no_inventaris),
        unit_name = COALESCE(NULLIF(TRIM(CAST(:unit_name AS text)), ''), u.unit_name),
        note = COALESCE(NULLIF(TRIM(CAST(:note AS text)), ''), u.note),
        description = COALESCE(NULLIF(TRIM(CAST(:description AS text)), ''), u.description),
        updatedby = :sys_user,
        updatedat = NOW(),
        modify_dt = NOW()
    FROM resolved_member rm
    WHERE REPLACE(UPPER(u.policeno), ' ', '') = REPLACE(UPPER(TRIM(CAST(:no_polisi AS text))), ' ', '')
      AND (:sys_role != 'Customer_Fleet' OR u.memberid = rm.member_id)
    RETURNING u.*
)
SELECT 
    u.id, 
    u.policeno AS no_polisi, 
    u.memberid, 
    u.merk, 
    u.model, 
    u.type, 
    u.year AS tahun, 
    u.chassisno AS no_rangka, 
    u.machineno AS no_mesin, 
    u.no_inventaris, 
    u.unit_name, 
    u.expired, 
    u.note, 
    u.description, 
    u.active AS status_aktif,
    f.foto_kendaraan
FROM updated_unit u
LEFT JOIN updated_fleet_foto f ON REPLACE(UPPER(f.no_polisi), ' ', '') = REPLACE(UPPER(u.policeno), ' ', '');"""

# 4. POST /kim3/hapus-kendaraan (c92748b2d20466d2b515d232bc77d0c0)
def mod_hapus_kendaraan(ep):
    ep['sqlQuery'] = """WITH resolved_member AS (
    SELECT m.id AS member_id
    FROM sch_pos.tbl_member m
    WHERE m.member_fleet_id = CAST(NULLIF(:sys_user, '') AS integer)
       OR (
           (LENGTH(REGEXP_REPLACE(COALESCE(m.mobilenumber, ''), '[^0-9]', '', 'g')) >= 8
            AND REGEXP_REPLACE(COALESCE(m.mobilenumber, ''), '[^0-9]', '', 'g') = (SELECT REGEXP_REPLACE(COALESCE(no_telepon, ''), '[^0-9]', '', 'g') FROM sch_fleet.pengguna WHERE id = CAST(NULLIF(:sys_user, '') AS integer)))
           OR LOWER(TRIM(m.membername)) = (SELECT LOWER(TRIM(nama_lengkap)) FROM sch_fleet.pengguna WHERE id = CAST(NULLIF(:sys_user, '') AS integer))
       )
    ORDER BY (CASE WHEN m.member_fleet_id = CAST(NULLIF(:sys_user, '') AS integer) THEN 1 ELSE 2 END) ASC, m.id DESC
    LIMIT 1
),
deleted_unit AS (
    UPDATE sch_pos.tbl_member_unit u SET
        active = false,
        deletedat = NOW(),
        deletedby = :sys_user,
        modify_dt = NOW()
    FROM resolved_member rm
    WHERE REPLACE(UPPER(u.policeno), ' ', '') = REPLACE(UPPER(TRIM(CAST(:no_polisi AS text))), ' ', '')
      AND (:sys_role != 'Customer_Fleet' OR u.memberid = rm.member_id)
    RETURNING u.id, u.policeno
),
deleted_fleet AS (
    UPDATE sch_fleet.kendaraan
    SET status_aktif = false, update_by = :sys_user, update_dt = NOW()
    WHERE REPLACE(UPPER(no_polisi), ' ', '') = REPLACE(UPPER(TRIM(CAST(:no_polisi AS text))), ' ', '')
      AND (:sys_role != 'Customer_Fleet' OR id_pelanggan = CAST(NULLIF(:sys_user, '') AS integer))
    RETURNING id, no_polisi
)
SELECT d.id, d.policeno AS no_polisi FROM deleted_unit d;"""

if __name__ == '__main__':
    update_endpoint('3bd72b98-f6f2-4291-a191-f5ff81aeea4b', mod_get_kendaraan)
    update_endpoint('ffb26016-6244-4fc6-bb48-cac7658297cd', mod_tambah_kendaraan)
    update_endpoint('573fabe62bdb0016bf1b2853ba9cefbe', mod_update_kendaraan)
    update_endpoint('c92748b2d20466d2b515d232bc77d0c0', mod_hapus_kendaraan)
    print("All 4 endpoints successfully updated in API Builder!")
