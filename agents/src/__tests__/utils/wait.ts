export default (wait: number) =>
  new Promise((resolve) => {
    setTimeout(resolve, wait);
  });
