-- Tạo tài khoản chỉ đọc cho Power BI (chạy bằng tài khoản quản trị PostgreSQL trên CSDL tpc_hr).
-- Đổi mật khẩu trước khi chạy; không ghi mật khẩu thật vào báo cáo.
CREATE ROLE powerbi_ro LOGIN PASSWORD 'doi_mat_khau_nay';
GRANT CONNECT ON DATABASE tpc_hr TO powerbi_ro;
GRANT USAGE ON SCHEMA public TO powerbi_ro;
GRANT SELECT ON tpc_labour_report, tpc_sales_forecast, tpc_shift, res_company TO powerbi_ro;
