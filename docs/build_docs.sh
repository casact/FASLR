#!/usr/bin/env bash
# Run on the server in the temporary directory uploaded by the Docs workflow.
set -euo pipefail

site=${SITE_DIR:-/var/www/faslr.com}
schema=${SCHEMA_DIR:-/root/schema}

test -s docs/_build/html/index.html
test -s sample.db

# Generate the schema in this run's staging directory before publishing either site.
java -jar "$schema/schemaspy-6.2.3.jar" -t sqlite-xerial \
    -dp "$schema/sqlite-jdbc-3.42.0.0.jar" -db sample.db -sso -s sample -cat % -o db

# Use FASLR as the display name and XML filename in SchemaSpy's output.
sed -i -e 's/sample\.db\.sample/FASLR/g' -e 's/sample\.db/FASLR/g' -e 's/\.sample//g' \
    db/{index,relationships,columns,anomalies,constraints,orphans,routines}.html
mv db/sample.db.sample.xml db/FASLR.xml

git -C "$site/media" pull --ff-only
cp -R docs/_build/html/. "$site/docs/"
cp -R db/. "$site/db/"
