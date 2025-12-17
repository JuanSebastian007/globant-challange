cd $path
$ErrorActionPreference = "Stop"
try {

   if (Test-Path python) {
       rmdir -r python
   }
   if (Test-Path python.zip) {
       rm python.zip
   }

   if (Test-Path driver-layer.zip) {
       rm driver-layer.zip
   }

   pip install --platform manylinux2014_x86_64 `
               --target=./python/lib/python3.13/site-packages `
               --implementation cp `
               --python-version 3.13 `
               --only-binary=:all: `
               --upgrade `
               -r requirements.txt

   rm -r ./python/lib/python3.13/site-packages/*-info

   if (Test-Path python) {

       if (Test-Path driver) {
           # If both exist, compress both 'python' and 'driver' into 'driver-layer.zip'
           Compress-Archive -Path python, driver/* -DestinationPath driver-layer.zip
       }
       elseif (Test-Path teradatasql) {
           #copy teradatasql to ./python/lib/python3.13/site-packages/
            cp -r teradatasql ./python/lib/python3.13/site-packages/teradatasql
            Compress-Archive -Path python -DestinationPath python.zip
       }
       elseif (Test-Path ibm_db){
            #copy ibm_db to ./python/lib/python3.13/site-packages/
            Compress-Archive -Path python -DestinationPath python.zip
       }
       else {
           # If only 'python' exists, compress it into 'python.zip'
           Compress-Archive -Path python -DestinationPath python.zip
       }
   }
   else {
       throw "Neither 'python' nor 'driver' folders were found."
   }

   if (Test-Path python) {
        rmdir -r python
   }

} catch {
   Write-Error "An error occurred: $_"
   exit 1
}
exit 0