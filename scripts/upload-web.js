// TODO: send every file in web/ to the website's S3 bucket, so the page can be opened from the bucket.
//   - PutObjectCommand from @aws-sdk/client-s3 (already in package.json), one call per file
//   - every file needs the right ContentType (text/html, text/css, text/javascript):
//     without it the browser downloads index.html instead of showing it
//   - MiniStack wants the bucket name in the path: new S3Client({ forcePathStyle: true })
//   - at the end, print the address of the page, with ?api=<the API's URL> (see npm run url)
// Run it with: ./bin/npm run upload

import { S3Client, PutObjectCommand } from "@aws-sdk/client-s3";
import { readdir, readFile } from "fs/promises";
import { execSync } from "child_process";

const BUCKET = "ev-chargers-web-local";
const CONTENT_TYPES = {
  ".html": "text/html",
  ".css": "text/css",
  ".js": "text/javascript",
};

const s3 = new S3Client({ forcePathStyle: true });

for( const file of await readdir("web") ) {
    const extension = file.slice(file.lastIndexOf("."));
    await s3.send(new PutObjectCommand({
      Bucket: BUCKET,
      Key: file,
      Body: await readFile(`web/${file}`),
      ContentType: CONTENT_TYPES[extension] || "application/octet-stream"
    }));
}   