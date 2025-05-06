document.addEventListener('DOMContentLoaded', function () {
  // Current user's email from hidden span
  window.currentUserEmail = document.querySelector('#user-email').textContent;

  // Navigation buttons
  document.querySelector('#inbox').addEventListener('click', () => load_mailbox('inbox'));
  document.querySelector('#sent').addEventListener('click', () => load_mailbox('sent'));
  document.querySelector('#archived').addEventListener('click', () => load_mailbox('archive'));
  document.querySelector('#compose').addEventListener('click', compose_email);

  // Form submission
  document.querySelector('#compose-form').addEventListener('submit', send_mail);

  // Default view
  load_mailbox('inbox');
});

function compose_email() {
  document.querySelector('#emails-view').style.display = 'none';
  document.querySelector('#compose-view').style.display = 'block';
  document.querySelector('#single-email-view').style.display = 'none';

  // Clear fields
  document.querySelector('#compose-recipients').value = '';
  document.querySelector('#compose-subject').value = '';
  document.querySelector('#compose-body').value = '';
}

function load_mailbox(mailbox) {
  document.querySelector('#emails-view').style.display = 'block';
  document.querySelector('#compose-view').style.display = 'none';
  document.querySelector('#single-email-view').style.display = 'none';

  document.querySelector('#emails-view').innerHTML = `<h3>${mailbox.charAt(0).toUpperCase() + mailbox.slice(1)}</h3>`;

  fetch(`/emails/${mailbox}`)
    .then(response => response.json())
    .then(emails => {
      emails.forEach(email => {
        const element = document.createElement('div');
        element.className = 'email-item';
        element.innerHTML = `
          <strong>${email.sender}</strong> - ${email.subject}
          <span style="float: right;">${email.timestamp}</span>
        `;
        element.style.border = '1px solid gray';
        element.style.padding = '10px';
        element.style.margin = '5px';
        element.style.cursor = 'pointer';
        element.style.backgroundColor = email.read ? 'lightgray' : 'white';

        element.addEventListener('click', () => view_email(email.id));
        document.querySelector('#emails-view').append(element);
      });
    });
}

function send_mail(event) {
  event.preventDefault();

  const recipients = document.querySelector('#compose-recipients').value;
  const subject = document.querySelector('#compose-subject').value;
  const body = document.querySelector('#compose-body').value;

  fetch('/emails', {
    method: 'POST',
    body: JSON.stringify({ recipients, subject, body })
  })
    .then(response => response.json())
    .then(result => {
      console.log(result);
      load_mailbox('sent');
    });
}

function view_email(email_id) {
  document.querySelector('#emails-view').style.display = 'none';
  document.querySelector('#compose-view').style.display = 'none';
  document.querySelector('#single-email-view').style.display = 'block';

  fetch(`/emails/${email_id}`)
    .then(response => response.json())
    .then(email => {
      const container = document.querySelector('#single-email-view');
      container.innerHTML = `
        <div><strong>From:</strong> ${email.sender}</div>
        <div><strong>To:</strong> ${email.recipients}</div>
        <div><strong>Subject:</strong> ${email.subject}</div>
        <div><strong>Timestamp:</strong> ${email.timestamp}</div>
        <hr>
        <div>${email.body}</div>
        <hr>
      `;

      // Mark as read
      fetch(`/emails/${email_id}`, {
        method: 'PUT',
        body: JSON.stringify({ read: true })
      });

      //archive and unarhive 
        const archiveButton = document.createElement('button');
        archiveButton.className = 'btn btn-sm btn-outline-primary mt-2';
        archiveButton.id = 'archive-button';
        archiveButton.textContent = email.archived ? 'Unarchive' : 'Archive';
        archiveButton.addEventListener('click', () => {
          fetch(`/emails/${email_id}`, {
            method: 'PUT',
            body: JSON.stringify({ archived: !email.archived })
          }).then(() => load_mailbox('inbox'));
        });
        container.appendChild(archiveButton);
      

      // Reply
      if (email.sender !== currentUserEmail) {
        const replyButton = document.createElement('button');
        replyButton.className = 'btn btn-sm btn-outline-primary mt-2 ms-2';
        replyButton.id = 'reply-button';
        replyButton.textContent = 'Reply';
        replyButton.addEventListener('click', () => reply_email(email));
        container.appendChild(replyButton);
      }
    });
}

function reply_email(email) {
  compose_email();

  document.querySelector('#compose-recipients').value = email.sender;

  let subject = email.subject;
  if (!subject.startsWith("Re: ")) {
    subject = "Re: " + subject;
  }
  document.querySelector('#compose-subject').value = subject;

  const body = `\n\nOn ${email.timestamp}, ${email.sender} wrote:\n${email.body}`;
  document.querySelector('#compose-body').value = body;
}
