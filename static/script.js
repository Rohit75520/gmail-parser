document.addEventListener("DOMContentLoaded", function() {
    const contentDiv = document.getElementById("content");

    // Check if the user is logged in
    fetch("/api/emails")
        .then(response => response.json())
        .then(data => {
            if (data.error) {
                // Not logged in, show login button
                contentDiv.innerHTML = '<a href="/authorize"><button>Login with Google</button></a>';
            } else {
                // Logged in, display email data
                displayEmailData(data);
            }
        });

    function displayEmailData(data) {
        contentDiv.innerHTML = `
            <button id="download-csv">Download CSV</button>
            <pre id="json-data">${JSON.stringify(data, null, 2)}</pre>
        `;

        document.getElementById("download-csv").addEventListener("click", function() {
            downloadCsv(data);
        });
    }

    function downloadCsv(data) {
        let csvContent = "data:text/csv;charset=utf-8,";
        csvContent += "Email ID,Number of Attachments,Attachment Name,File Type,Summary\n";

        data.forEach(email => {
            csvContent += `${email.email_id},${email.no_of_attachments},${email.attachment_name},${email.file_type},"${email.summary}"\n`;
        });

        const encodedUri = encodeURI(csvContent);
        const link = document.createElement("a");
        link.setAttribute("href", encodedUri);
        link.setAttribute("download", "emails.csv");
        document.body.appendChild(link); // Required for FF

        link.click();
    }
});
