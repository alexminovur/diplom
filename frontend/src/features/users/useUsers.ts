// import { useState } from "react";
// import { getUsers } from "./users";
// // import { User } from "./user";
//
// export function useUsers() {
//   // const [users, setUsers] = useState<User[] | null>(null);
//
//   async function load() {
//     const data = await getUsers();
//     setUsers(data);
//     setTimeout(() => setUsers(null), 3000);
//   }
//
//   return { users, load };
// }