"""Tạo tài khoản nhân sự hoặc công ty. Mã truy cập chỉ in ra một lần, hệ thống không lưu lại.

    python -m app.db.create_account staff --role lecturer --name "Vũ Hoàng Nam"
    python -m app.db.create_account company --code MINHPHAT --name "Bán lẻ Minh Phát"
    python -m app.db.create_account staff --role company --company MINHPHAT --name "Lê Bích Ngọc"
"""

import argparse
import secrets

from sqlalchemy import select

from app.db.session import SessionLocal
from app.models import Company, StaffMember
from app.models.staff_member import STAFF_ROLES
from app.services.access import hash_code, new_access_code


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="kind", required=True)
    company = commands.add_parser("company")
    company.add_argument("--code", required=True)
    company.add_argument("--name", required=True)
    staff = commands.add_parser("staff")
    staff.add_argument("--role", choices=STAFF_ROLES, required=True)
    staff.add_argument("--name", required=True)
    staff.add_argument("--company", help="Mã công ty, bắt buộc với vai trò company.")
    args = parser.parse_args()

    with SessionLocal.begin() as db:
        if args.kind == "company":
            db.add(Company(code=args.code, name=args.name, reader_token=secrets.token_urlsafe(24)))
            print(f"Đã tạo công ty {args.name}.")
            return
        if (args.role == "company") != bool(args.company):
            parser.error("--company chỉ dùng, và bắt buộc phải có, với vai trò company.")
        owner = db.scalar(select(Company).where(Company.code == args.company)) if args.company else None
        if args.company and owner is None:
            parser.error("Không tìm thấy công ty này. Hãy tạo công ty trước.")
        code = new_access_code()
        db.add(StaffMember(name=args.name, role=args.role, company_id=owner.id if owner else None,
                           code_hash=hash_code(code)))
        print(f"Mã truy cập của {args.name}: {code}")


if __name__ == "__main__":
    main()
