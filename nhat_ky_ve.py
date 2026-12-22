def merge_logs(log_a, log_b):
    """Trộn hai nhật ký theo thời điểm và loại các mã giao dịch trùng."""
    merged = []
    seen_codes = set()
    duplicates = 0
    i = 0
    j = 0

    # Khi cùng thời điểm, lấy bản ghi của máy chủ A trước.
    while i < len(log_a) and j < len(log_b):
        if log_a[i][0] <= log_b[j][0]:
            record = log_a[i]
            i += 1
        else:
            record = log_b[j]
            j += 1

        # Dùng mã giao dịch để nhận ra bản ghi đã xuất hiện ở nguồn kia.
        if record[1] in seen_codes:
            duplicates += 1
        else:
            merged.append(record)
            seen_codes.add(record[1])

    # Vẫn phải kiểm tra trùng cho phần còn lại của A.
    while i < len(log_a):
        record = log_a[i]
        if record[1] in seen_codes:
            duplicates += 1
        else:
            merged.append(record)
            seen_codes.add(record[1])
        i += 1

    # Và kiểm tra trùng cho phần còn lại của B.
    while j < len(log_b):
        record = log_b[j]
        if record[1] in seen_codes:
            duplicates += 1
        else:
            merged.append(record)
            seen_codes.add(record[1])
        j += 1

    return merged, duplicates


def valid_tickets(log):
    """Tính vé hiệu lực và tạo cảnh báo cho giao dịch bất thường."""
    active_tickets = []
    active_set = set()
    warnings = []

    for timestamp, transaction_code, action, ticket_code in log:
        if action == "bán":
            if ticket_code in active_set:
                warnings.append(
                    f"{timestamp} {transaction_code}: vé {ticket_code} đã bán"
                )
            else:
                active_tickets.append(ticket_code)
                active_set.add(ticket_code)
        elif action == "hủy":
            if ticket_code not in active_set:
                warnings.append(
                    f"{timestamp} {transaction_code}: hủy vé {ticket_code} chưa bán"
                )
            else:
                active_set.remove(ticket_code)
                active_tickets.remove(ticket_code)
        else:
            warnings.append(
                f"{timestamp} {transaction_code}: loại giao dịch lạ {action}"
            )

    return active_tickets, warnings


def report(log_a, log_b):
    """Tạo báo cáo đối soát dưới dạng list các dòng văn bản."""
    merged, duplicates = merge_logs(log_a, log_b)
    active_tickets, warnings = valid_tickets(merged)

    lines = [
        f"Giao dịch: {len(merged)} | Bỏ trùng: {duplicates} | Vé còn hiệu lực: {len(active_tickets)}"
    ]
    for warning in warnings:
        lines.append(f"Cảnh báo {warning}")
    return lines


if __name__ == "__main__":
    # (thời điểm, mã giao dịch, loại giao dịch, mã vé)
    log_a = [
        ("07:00:00", "G01", "bán", "V101"),
        ("07:00:09", "G02", "bán", "V102"),
        ("07:02:00", "G04", "hủy", "V103"),
        ("07:03:10", "G05", "bán", "V102"),
        ("07:05:30", "G06", "hủy", "V109"),
        ("07:07:00", "G07", "đổi", "V107"),
    ]
    log_b = [
        ("07:00:00", "G01", "bán", "V101"),
        ("07:00:09", "G03", "bán", "V103"),
        ("07:02:00", "G04", "hủy", "V103"),
    ]

    merged, duplicate_count = merge_logs(log_a, log_b)
    print("Thứ tự:", ", ".join(record[1] for record in merged), "| bỏ", duplicate_count)
    for line in report(log_a, log_b):
        print(line)
    print(report([], []))
