require "fileinto";
# Spam only when the status starts with "Yes" (a substring match also hit test names containing "yes")
if header :matches "X-Spam-Status" "Yes*" {
    fileinto "Junk";
}
