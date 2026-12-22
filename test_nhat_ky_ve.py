from nhat_ky_ve import merge_logs, valid_tickets, report


def test_merge_bo_trung_va_giu_thu_tu_a_truoc_khi_cung_gio():
    log_a = [("07:00:00", "G1", "bán", "V1"), ("07:01:00", "G2", "bán", "V2")]
    log_b = [("07:00:00", "G1", "bán", "V1"), ("07:00:30", "G3", "bán", "V3")]
    merged, dropped = merge_logs(log_a, log_b)
    assert [row[1] for row in merged] == ["G1", "G3", "G2"]
    assert dropped == 1


def test_merge_nguon_rong_va_khong_sua_dau_vao():
    log_a = [("07:00:00", "A", "bán", "V1")]
    original = log_a.copy()
    assert merge_logs(log_a, []) == (log_a, 0)
    assert log_a == original
    assert merge_logs([], []) == ([], 0)


def test_valid_tickets_ban_huy_va_canh_bao():
    log = [
        ("07:00:00", "G1", "bán", "V1"),
        ("07:01:00", "G2", "bán", "V1"),
        ("07:02:00", "G3", "hủy", "V9"),
        ("07:03:00", "G4", "đổi", "V2"),
        ("07:04:00", "G5", "bán", "V2"),
        ("07:05:00", "G6", "hủy", "V1"),
    ]
    active, warnings = valid_tickets(log)
    assert active == ["V2"]
    assert warnings == [
        "07:01:00 G2: vé V1 đã bán",
        "07:02:00 G3: hủy vé V9 chưa bán",
        "07:03:00 G4: loại giao dịch lạ đổi",
    ]


def test_report_rong():
    assert report([], []) == ["Giao dịch: 0 | Bỏ trùng: 0 | Vé còn hiệu lực: 0"]


def test_hai_log_lon_va_du_lieu_goc_khong_doi():
    log_a = [(f"{i // 3600:02d}:{(i // 60) % 60:02d}:{i % 60:02d}", f"A{i}", "bán", f"V{i}") for i in range(48000)]
    log_b = [(f"{i // 3600:02d}:{(i // 60) % 60:02d}:{i % 60:02d}", f"B{i}", "bán", f"W{i}") for i in range(48000)]
    a_first = log_a[0]
    b_first = log_b[0]
    merged, dropped = merge_logs(log_a, log_b)
    assert len(merged) == 96000
    assert dropped == 0
    assert log_a[0] == a_first and log_b[0] == b_first
