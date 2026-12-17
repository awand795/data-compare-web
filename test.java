import net.sf.jsqlparser.parser.CCJSqlParserUtil;
import net.sf.jsqlparser.statement.Statement;
import net.sf.jsqlparser.statement.select.Select;

public class test {
    public static void main(String[] args) {
        String sql = "SELECT EXTRACT(YEAR FROM a.tgl_fak_jl) >= 2025 FROM my_table a;";
        try {
            Statement stmt = CCJSqlParserUtil.parse(sql);
            System.out.println(stmt.toString());
        } catch (Exception e) {
            e.printStackTrace();
        }
    }
}
