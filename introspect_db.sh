#!/bin/bash
# Database introspection script using psql

HOST="ldb.acufy.ai"
PORT="5432"
DB="reso_mls"
USER="vravilla"

export PGPASSWORD="lRaVilla!26@"

output_file="db_schema_report.md"

{
    echo "# Database Schema Report"
    echo ""
    echo "Generated: $(date -u +%Y-%m-%dT%H:%M:%SZ)"
    echo "Database: $DB@$HOST:$PORT"
    echo ""
    echo "---"
    echo ""

    # PostgreSQL version
    echo "## PostgreSQL Version"
    echo ""
    psql -h "$HOST" -p "$PORT" -U "$USER" -d "$DB" -t -c "SELECT version();"
    echo ""
    echo "---"
    echo ""

    # 1. Tables
    echo "## 1. Tables"
    echo ""
    echo "| Table Name | Type |"
    echo "|---|---|"
    psql -h "$HOST" -p "$PORT" -U "$USER" -d "$DB" -t -c "
        SELECT table_name || ' | ' || table_type
        FROM information_schema.tables
        WHERE table_schema = 'public'
        ORDER BY table_name;
    " | sed 's/^/| /' | sed 's/ |/ |/'
    echo ""
    echo "---"
    echo ""

    # 2. Columns
    echo "## 2. Columns"
    echo ""
    echo "| Table | Column | Type | Max Len | Nullable | Default | UDT |"
    echo "|---|---|---|---|---|---|---|"
    psql -h "$HOST" -p "$PORT" -U "$USER" -d "$DB" -t -c "
        SELECT
            t.table_name || ' | ' ||
            c.column_name || ' | ' ||
            c.data_type || ' | ' ||
            COALESCE(c.character_maximum_length::text, '') || ' | ' ||
            c.is_nullable || ' | ' ||
            COALESCE(c.column_default, '') || ' | ' ||
            c.udt_name
        FROM information_schema.tables t
        JOIN information_schema.columns c ON t.table_name = c.table_name
        WHERE t.table_schema = 'public'
        ORDER BY t.table_name, c.ordinal_position;
    " | sed 's/^/| /' | sed 's/ |/ |/'
    echo ""
    echo "---"
    echo ""

    # 3. Indexes
    echo "## 3. Indexes"
    echo ""
    echo "| Index Name | Table | Definition |"
    echo "|---|---|---|"
    psql -h "$HOST" -p "$PORT" -U "$USER" -d "$DB" -t -c "
        SELECT
            indexname || ' | ' ||
            tablename || ' | ' ||
            '`' || indexdef || '`'
        FROM pg_indexes
        WHERE schemaname = 'public'
        ORDER BY tablename, indexname;
    " | sed 's/^/| /' | sed 's/ |/ |/'
    echo ""
    echo "---"
    echo ""

    # 4. Foreign Keys
    echo "## 4. Foreign Keys"
    echo ""
    echo "| Table | Column | References | Foreign Column |"
    echo "|---|---|---|---|"
    psql -h "$HOST" -p "$PORT" -U "$USER" -d "$DB" -t -c "
        SELECT
            tc.table_name || ' | ' ||
            kcu.column_name || ' | ' ||
            ccu.table_name || ' | ' ||
            ccu.column_name
        FROM information_schema.table_constraints tc
        JOIN information_schema.key_column_usage kcu ON tc.constraint_name = kcu.constraint_name
        JOIN information_schema.constraint_column_usage ccu ON ccu.constraint_name = tc.constraint_name
        WHERE tc.constraint_type = 'FOREIGN KEY'
        ORDER BY tc.table_name;
    " | sed 's/^/| /' | sed 's/ |/ |/'
    echo ""
    echo "---"
    echo ""

    # 5. Vector/Embedding columns
    echo "## 5. Vector & Embedding Columns"
    echo ""
    echo "| Table | Column | Type |"
    echo "|---|---|---|"
    psql -h "$HOST" -p "$PORT" -U "$USER" -d "$DB" -t -c "
        SELECT
            table_name || ' | ' ||
            column_name || ' | ' ||
            udt_name
        FROM information_schema.columns
        WHERE udt_name IN ('vector','halfvec','sparsevec')
           OR column_name LIKE '%embed%'
           OR column_name LIKE '%vector%'
        ORDER BY table_name, column_name;
    " | sed 's/^/| /' | sed 's/ |/ |/'
    echo ""
    echo "---"
    echo ""

    # 6. Row counts
    echo "## 6. Row Counts"
    echo ""
    echo "| Table | Row Count |"
    echo "|---|---|"
    psql -h "$HOST" -p "$PORT" -U "$USER" -d "$DB" -t -c "
        SELECT
            relname || ' | ' ||
            n_live_tup::text
        FROM pg_stat_user_tables
        ORDER BY n_live_tup DESC;
    " | sed 's/^/| /' | sed 's/ |/ |/'
    echo ""

} > "$output_file"

echo "✅ Database introspection complete!"
echo "📄 Report written to: $output_file"
