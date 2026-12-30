# Switch on Google and email sign-in

Accounts on one device work already. These steps add sign-in, so accounts and settings follow you to every device. It's free, and takes about 10 minutes. You need a Google account.

1. Open https://console.firebase.google.com and click **Create a project**. Name it `akshaj-chatbot`. Turn Google Analytics **off**.
2. In the menu, open **Authentication** and click **Get started**. Under **Sign-in method**, switch on **Email/Password** (leave "Email link" off) and **Google**.
3. In **Authentication → Settings → Authorized domains**, add `akshajtripathi24-ui.github.io`.
4. Open **Firestore Database**, click **Create database**, and choose **production mode**.
5. In Firestore's **Rules** tab, replace everything with the contents of `firestore.rules`, then click **Publish**. This is what keeps each person's accounts private.
6. Open **Project settings** (the gear), scroll to **Your apps**, and click the web icon `</>`. Name it `Akshaj Chatbot` and register it.
7. Firebase shows a `firebaseConfig` block. Put it in `js/firebase-config.js` as `export default { … };`. It isn't a password: it's fine for it to be public.

What's saved online: the email, and each account's name, picture and settings. Chats, files and learned facts are never sent.

Free limits (December 2026): 3,000 people a day, 1,000 confirmation emails a day and 150 password-reset emails a day.
